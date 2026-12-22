import frappe
from frappe.tests import IntegrationTestCase

from sales_mobile.documents import filter_row, layout_with_values, meta_layout


class TestSalesMobileDocuments(IntegrationTestCase):
	def test_meta_layout_groups_into_tabs_sections_columns(self):
		tabs = meta_layout("Leave Application")
		self.assertTrue(tabs)
		for tab in tabs:
			self.assertIn("sections", tab)
			for section in tab["sections"]:
				self.assertIn("columns", section)
				for column in section["columns"]:
					self.assertIn("fields", column)

	def test_layout_with_values_drops_raw_defaults_and_adds_issubmittable(self):
		tabs = meta_layout("Leave Application")
		doc = frappe.new_doc("Leave Application")
		prepared = layout_with_values(tabs, doc, 1, set())
		fields = [field for tab in prepared for section in tab["sections"] for column in section["columns"] for field in column["fields"]]
		self.assertTrue(fields)
		for field in fields:
			self.assertEqual(field["issubmittable"], 1)
			if "default" in field:
				self.assertNotEqual(field["default"], "")

	def test_layout_respects_the_allowed_fieldnames(self):
		tabs = meta_layout("Leave Application")
		doc = frappe.new_doc("Leave Application")
		prepared = layout_with_values(tabs, doc, 1, {"leave_type"})
		fields = [field for tab in prepared for section in tab["sections"] for column in section["columns"] for field in column["fields"]]
		self.assertEqual([field["fieldname"] for field in fields], ["leave_type"])

	def test_filter_row_splits_select_options(self):
		df = frappe._dict(
			fieldname="status",
			label="Status",
			fieldtype="Select",
			options="Open\nApproved\nRejected",
		)
		row = filter_row(df)
		self.assertEqual(row["fieldname"], "status")
		self.assertEqual([option["value"] for option in row["options"]], ["Open", "Approved", "Rejected"])
