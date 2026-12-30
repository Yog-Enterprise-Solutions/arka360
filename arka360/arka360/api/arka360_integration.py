import json
import requests
import frappe

SETTINGS_DOCTYPE = "Arka360 Settings"
PARTNER_KEY_HEADER = "X-Arka-Partner-Key"

CREATE_LEAD_PATH = "/webhook/solarblocks/create-lead"
CREATE_DESIGN_PATH = "/webhook/solarblocks/create-design"


class ArkaKeyRejected(Exception):
	"""Arka360 answered 401/403: the partner key is wrong, revoked or rotated."""


def _get_settings():
	"""Return (base_url, partner_key, timeout), or None if the integration is disabled."""
	settings = frappe.get_single(SETTINGS_DOCTYPE)
	if not settings.enabled:
		return None

	key = settings.get_password("partner_key", raise_exception=False)
	if not key:
		frappe.throw("Arka360: Partner Key is not set. Add it in Arka360 Settings.")

	base_url = (settings.base_url or "").strip().rstrip("/")
	if not base_url.lower().startswith("https://"):
		frappe.throw("Arka360: Base URL in Arka360 Settings must use HTTPS.")

	return base_url, key, settings.timeout or 20


def _post(cfg, path, payload):
	"""POST `payload` to Arka360 with the partner key. Returns (url, response).

	Raises ArkaKeyRejected on 401/403 and requests' exceptions on any other failure.
	Redirects are never followed so the key can't be forwarded to another host.
	"""
	base_url, key, timeout = cfg
	url = base_url + path

	response = requests.post(
		url,
		json=payload,
		headers={"Content-Type": "application/json", PARTNER_KEY_HEADER: key},
		timeout=timeout,
		verify=True,
		allow_redirects=False,
	)

	if response.status_code in (401, 403):
		raise ArkaKeyRejected(_req_res_log(url, payload, response))
	if 300 <= response.status_code < 400:
		raise requests.exceptions.HTTPError(
			f"Unexpected redirect ({response.status_code}) from Arka360", response=response
		)
	return url, response


def _parse_json(response):
	if not response.content:
		return None
	try:
		return response.json()
	except Exception:
		return None


def _req_res_log(url, payload, response):
	# The partner key is deliberately never written to logs.
	return (
		f"--- REQUEST ---\n"
		f"URL: {url}\n"
		f"Headers: Content-Type: application/json, {PARTNER_KEY_HEADER}: [REDACTED]\n"
		f"Body:\n{json.dumps(payload, indent=2)}\n\n"
		f"--- RESPONSE ---\n"
		f"Status: {response.status_code}\n"
		f"Body: {response.text or '(empty)'}"
	)


def create_lead_in_arka360(doc, method=None):
	if doc.lead_id_arka360:
		return
	create_lead_in_arka360_for_opportunity(doc)


def create_design_for_new_quotes(doc, method=None):
	if not doc.lead_id_arka360:
		return

	try:
		cfg = _get_settings()
	except frappe.ValidationError as e:
		# Don't block saving the Opportunity over a design sync
		frappe.log_error(title="Arka360 Create Design — Not Configured", message=f"Opportunity: {doc.name}\n{e}")
		return
	if cfg is None:
		return

	# Snapshot of the doc as it was before this save (None if this is a brand new insert)
	old_doc = doc.get_doc_before_save()
	old_rows_by_name = {}
	if old_doc:
		for old_row in old_doc.get('custom_quotes') or []:
			old_rows_by_name[old_row.name] = old_row

	for row in doc.custom_quotes or []:
		if not row.design_name:
			continue

		old_row = old_rows_by_name.get(row.name)

		if old_row is None:
			# Row didn't exist before this save -> first time it's been added
			design_name_changed = True
		else:
			design_name_changed = old_row.design_name != row.design_name

		if not design_name_changed:
			continue  # nothing changed for this row, skip the API call


		payload = {
			"name": row.name,
			"lead_id": int(doc.lead_id_arka360),
			"design_name": row.design_name,
			"is_duplicated": row.is_duplicated,
			"original_name": row.original_name,
		}

		try:
			url, response = _post(cfg, CREATE_DESIGN_PATH, payload)
			log_detail = _req_res_log(url, payload, response)
			response.raise_for_status()
			data = _parse_json(response)

			if data is None:
				frappe.log_error(
					title="Arka360 Create Design — Empty Response",
					message=f"Opportunity: {doc.name}\nRow: {row.name}\n\n{log_detail}",
				)
				continue

			if not isinstance(data, dict):
				frappe.log_error(
					title="Arka360 Create Design — Unexpected Response Shape",
					message=f"Opportunity: {doc.name}\nRow: {row.name}\nExpected dict, got {type(data).__name__}\n\n{log_detail}",
				)
				frappe.db.set_value("Opprtunity Quote", row.name, "arka360_synced", 1)
				continue

			if data.get("success"):
				frappe.db.set_value("Opprtunity Quote", row.name, "arka360_synced", 1)
				# No payload here: it carries customer data and the call succeeded
				frappe.log_error(
					title="Arka360 Create Design — Success",
					message=f"Opportunity: {doc.name}\nRow: {row.name}\nStatus: {response.status_code}",
				)
			else:
				frappe.log_error(
					title="Arka360 Create Design — Failed",
					message=f"Opportunity: {doc.name}\nRow: {row.name}\n\n{log_detail}",
				)

		except ArkaKeyRejected as e:
			frappe.log_error(
				title="Arka360 Create Design — Key Rejected",
				message=f"Opportunity: {doc.name}\nRow: {row.name}\nUpdate the Partner Key in Arka360 Settings.\n\n{e}",
			)
			return  # every remaining row would be rejected the same way

		except requests.exceptions.RequestException as e:
			frappe.log_error(
				title="Arka360 Create Design — Request Error",
				message=f"Opportunity: {doc.name}\nRow: {row.name}\nError: {e}\n\nPayload:\n{json.dumps(payload, indent=2)}",
			)


@frappe.whitelist()
def create_lead_in_arka360_for_opportunity(opportunity):
	if isinstance(opportunity, str):
		# Reached from the client: only users who can edit this Opportunity may trigger it
		doc = frappe.get_doc("Opportunity", opportunity)
		doc.check_permission("write")
	else:
		doc = opportunity

	cfg = _get_settings()
	if cfg is None:
		return

	address_parts = filter(None, [
		doc.custom_street,
		doc.custom_city,
		doc.custom_state,
		doc.custom_postal_code,
		doc.custom_country,
	])
	full_address = ", ".join(address_parts)

	payload = {
		"first_name": doc.custom_first_name or "",
		"last_name": doc.custom_last_name or "",
		"email": doc.custom_email or "",
		"phone": doc.custom_phone_number or "",
		"address": full_address,
		"city": doc.custom_city or "",
		"state": doc.custom_state or "",
		"zipcode": doc.custom_postal_code or "",
		"country": doc.custom_country or "",
		"source": "SolarBlocks",
	}

	if doc.lead_id_arka360:
		payload["lead_id"] = doc.lead_id_arka360

	try:
		url, response = _post(cfg, CREATE_LEAD_PATH, payload)
		log_detail = _req_res_log(url, payload, response)
		response.raise_for_status()
		data = _parse_json(response)

		if not isinstance(data, dict):
			frappe.log_error(
				title="Arka360 Create Lead — Empty or Unexpected Response",
				message=f"Opportunity: {doc.name}\n\n{log_detail}",
			)
			return

		if data.get("success"):
			doc.lead_id_arka360 = str(data["lead_id"])
			# No payload here: it carries customer data and the call succeeded
			frappe.log_error(
				title="Arka360 Create Lead — Success",
				message=f"Opportunity: {doc.name}\nlead_id_arka360: {data['lead_id']}\nStatus: {response.status_code}",
			)
		else:
			frappe.log_error(
				title="Arka360 Create Lead — Failed",
				message=f"Opportunity: {doc.name}\n\n{log_detail}",
			)
			frappe.throw(f"Arka360: Could not create lead — {data.get('message', 'unknown error')}")

	except ArkaKeyRejected as e:
		frappe.log_error(
			title="Arka360 Create Lead — Key Rejected",
			message=f"Opportunity: {doc.name}\n\n{e}",
		)
		frappe.throw("Arka360: The access key was rejected. Ask an administrator to update the Partner Key in Arka360 Settings.")

	except requests.exceptions.RequestException as e:
		frappe.log_error(
			title="Arka360 Create Lead — Request Error",
			message=f"Opportunity: {doc.name}\nError: {e}\n\nPayload:\n{json.dumps(payload, indent=2)}",
		)
		frappe.throw(f"Arka360: Failed to reach the API — {e}")
