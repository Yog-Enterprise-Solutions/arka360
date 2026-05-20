import json
import requests
import frappe

ARKA360_CREATE_LEAD_URL = "https://integration.arka360.com/webhook/solarblocks/create-lead"
ARKA360_CREATE_DESIGN_URL = "https://integration.arka360.com/webhook/solarblocks/create-design"


def _parse_json(response):
	if not response.content:
		return None
	try:
		return response.json()
	except Exception:
		return None


def _req_res_log(url, payload, response):
	return (
		f"--- REQUEST ---\n"
		f"URL: {url}\n"
		f"Headers: Content-Type: application/json\n"
		f"Body:\n{json.dumps(payload, indent=2)}\n\n"
		f"--- RESPONSE ---\n"
		f"Status: {response.status_code}\n"
		f"Headers: {dict(response.headers)}\n"
		f"Body: {response.text or '(empty)'}"
	)


def create_lead_in_arka360(doc, method=None):
	if doc.lead_id_arka360:
		return
	create_lead_in_arka360_for_opportunity(doc.name)

def create_design_for_new_quotes(doc, method=None):
	if not doc.lead_id_arka360:
		return

	for row in doc.custom_quotes or []:
		if row.arka360_synced:
			continue

		payload = {
			"name": row.name,
			"lead_id": int(doc.lead_id_arka360),
		}

		try:
			response = requests.post(ARKA360_CREATE_DESIGN_URL, json=payload, timeout=20)
			log_detail = _req_res_log(ARKA360_CREATE_DESIGN_URL, payload, response)
			response.raise_for_status()
			data = _parse_json(response)

			if data is None:
				frappe.log_error(
					title="Arka360 Create Design — Empty Response",
					message=f"Opportunity: {doc.name}\nRow: {row.name}\n\n{log_detail}",
				)
				continue

			if not isinstance(data, dict):
				# API returned a list or unexpected type — log and mark synced to avoid retrying
				frappe.log_error(
					title="Arka360 Create Design — Unexpected Response Shape",
					message=f"Opportunity: {doc.name}\nRow: {row.name}\nExpected dict, got {type(data).__name__}\n\n{log_detail}",
				)
				frappe.db.set_value("Opprtunity Quote", row.name, "arka360_synced", 1)
				continue

			if data.get("success"):
				frappe.db.set_value("Opprtunity Quote", row.name, "arka360_synced", 1)
				frappe.log_error(
					title="Arka360 Create Design — Success",
					message=f"Opportunity: {doc.name}\nRow: {row.name}\n\n{log_detail}",
				)
			else:
				frappe.log_error(
					title="Arka360 Create Design — Failed",
					message=f"Opportunity: {doc.name}\nRow: {row.name}\n\n{log_detail}",
				)

		except requests.exceptions.RequestException as e:
			frappe.log_error(
				title="Arka360 Create Design — Request Error",
				message=f"Opportunity: {doc.name}\nRow: {row.name}\nError: {e}\n\nURL: {ARKA360_CREATE_DESIGN_URL}\nPayload:\n{json.dumps(payload, indent=2)}",
			)

@frappe.whitelist()
def create_lead_in_arka360_for_opportunity(opportunity):
	doc = frappe.get_doc("Opportunity", opportunity) if isinstance(opportunity, str) else opportunity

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
		response = requests.post(ARKA360_CREATE_LEAD_URL, json=payload, timeout=20)
		log_detail = _req_res_log(ARKA360_CREATE_LEAD_URL, payload, response)
		response.raise_for_status()
		data = _parse_json(response)

		if data is None:
			frappe.log_error(
				title="Arka360 Create Lead — Empty Response",
				message=f"Opportunity: {doc.name}\n\n{log_detail}",
			)
			return

		if data.get("success"):
			doc.lead_id_arka360 = str(data["lead_id"])
			frappe.log_error(
				title="Arka360 Create Lead — Success",
				message=f"Opportunity: {doc.name}\nlead_id_arka360: {data['lead_id']}\n\n{log_detail}",
			)
		else:
			frappe.log_error(
				title="Arka360 Create Lead — Failed",
				message=f"Opportunity: {doc.name}\n\n{log_detail}",
			)
			frappe.throw(f"Arka360: Could not create lead — {data.get('message', 'unknown error')}")

	except requests.exceptions.RequestException as e:
		frappe.log_error(
			title="Arka360 Create Lead — Request Error",
			message=f"Opportunity: {doc.name}\nError: {e}\n\nURL: {ARKA360_CREATE_LEAD_URL}\nPayload:\n{json.dumps(payload, indent=2)}",
		)
		frappe.throw(f"Arka360: Failed to reach the API — {e}")
