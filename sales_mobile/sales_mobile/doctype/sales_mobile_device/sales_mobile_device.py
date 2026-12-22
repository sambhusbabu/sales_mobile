import frappe
from frappe.model.document import Document


class SalesMobileDevice(Document):
	def before_insert(self):
		self.user = self.user or frappe.session.user
