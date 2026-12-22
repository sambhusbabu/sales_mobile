import frappe
from frappe.tests import IntegrationTestCase

from sales_mobile.api import get_login_branding, ping


class TestSalesMobileGuestApi(IntegrationTestCase):
	def test_ping_has_no_session(self):
		frappe.set_user("Guest")
		self.addCleanup(frappe.set_user, "Administrator")
		self.assertEqual(ping(), {"ok": 1, "app": "sales_mobile"})

	def test_login_branding_falls_back_to_defaults(self):
		frappe.set_user("Guest")
		self.addCleanup(frappe.set_user, "Administrator")
		branding = get_login_branding()
		self.assertEqual(branding["app_name"], "Sales Mobile")
		self.assertEqual(branding["login_text"], "Welcome back")
		self.assertIn("icon", branding)
		self.assertIn("image", branding)
