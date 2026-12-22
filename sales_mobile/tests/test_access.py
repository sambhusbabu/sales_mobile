import frappe
from frappe.tests import IntegrationTestCase

from sales_mobile.access import modules_payload, require_module, update_payload, version_is_older


class TestSalesMobileAccess(IntegrationTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.settings = frappe.get_doc("Sales Mobile Settings")

	def test_modules_payload_is_all_true_by_default(self):
		payload = modules_payload(self.settings)
		self.assertTrue(payload)
		self.assertTrue(all(isinstance(value, bool) for value in payload.values()))

	def test_require_module_blocks_a_disabled_module(self):
		self.settings.enable_deal = 0
		self.settings.save()
		self.addCleanup(self._enable_deal)
		with self.assertRaises(frappe.PermissionError):
			require_module("deal")

	def test_require_module_allows_an_enabled_module(self):
		self.assertTrue(require_module("lead"))

	def _enable_deal(self):
		self.settings.reload()
		self.settings.enable_deal = 1
		self.settings.save()

	def test_version_comparison(self):
		self.assertTrue(version_is_older("1.2.3", "1.3.0"))
		self.assertFalse(version_is_older("1.3.0", "1.3.0"))
		self.assertFalse(version_is_older(None, "1.0.0"))

	def test_force_update_only_below_the_minimum(self):
		settings = frappe._dict(
			force_update=1,
			minimum_app_version="2.0.0",
			ios_minimum_version=None,
			ios_latest_version="2.1.0",
			android_minimum_version=None,
			android_latest_version="2.1.0",
			ios_store_url=None,
			android_store_url=None,
			update_message="Please update",
		)
		self.assertTrue(update_payload(settings, "ios", "1.9.0")["force"])
		self.assertFalse(update_payload(settings, "ios", "2.0.0")["force"])
		self.assertTrue(update_payload(settings, "android", "1.9.0")["update_available"])
