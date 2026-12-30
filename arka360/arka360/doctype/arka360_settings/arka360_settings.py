import frappe
from frappe import _
from frappe.model.document import Document


class Arka360Settings(Document):
	def validate(self):
		self.base_url = (self.base_url or "").strip().rstrip("/")
		if not self.base_url.lower().startswith("https://"):
			frappe.throw(_("Base URL must use HTTPS."))

		# Don't touch the field when it holds the masked placeholder shown in the UI
		if self.partner_key and "*" not in self.partner_key:
			self.partner_key = self.partner_key.strip()

		if self.enabled and not self.get_password("partner_key", raise_exception=False):
			frappe.throw(_("Partner Key is required while Arka360 integration is enabled."))

		if not self.timeout or self.timeout < 1:
			self.timeout = 20
