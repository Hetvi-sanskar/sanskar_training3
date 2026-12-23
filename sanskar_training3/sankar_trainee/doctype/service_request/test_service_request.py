# Copyright (c) 2026, Hetvi and Contributors
# See license.txt

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, today

from sanskar_training3 import api

# On IntegrationTestCase, the doctype test records and all
# link-field test record dependencies are recursively loaded
# Use these module variables to add/remove to/from that list
EXTRA_TEST_RECORD_DEPENDENCIES = []  # eg. ["User"]
IGNORE_TEST_RECORD_DEPENDENCIES = ["Customer", "Item", "Employee"]


class IntegrationTestServiceRequest(IntegrationTestCase):
	"""
	Integration tests for ServiceRequest and its whitelisted APIs.
	"""

	def test_ping_endpoint_and_whitelist_methods(self):
		self.assertEqual(api.ping(), "Service Request API is up")
		self.assertIn(api.ping, frappe.guest_methods)
		self.assertNotIn(api.create_request, frappe.guest_methods)
		self.assertNotIn(api.get_request, frappe.guest_methods)
		self.assertNotIn(api.list_requests, frappe.guest_methods)
		self.assertNotIn(api.update_status, frappe.guest_methods)

		self.assertEqual(frappe.allowed_http_methods_for_whitelisted_func[api.create_request], ["POST"])
		self.assertEqual(frappe.allowed_http_methods_for_whitelisted_func[api.update_status], ["POST"])
		self.assertEqual(frappe.allowed_http_methods_for_whitelisted_func[api.get_request], ["GET"])
		self.assertEqual(frappe.allowed_http_methods_for_whitelisted_func[api.list_requests], ["GET"])
		self.assertEqual(frappe.allowed_http_methods_for_whitelisted_func[api.ping], ["GET"])

	def test_guest_permission_checks(self):
		try:
			frappe.set_user("Guest")
			with self.assertRaises(frappe.PermissionError):
				api.create_request(customer="Test", item="Test", sla_date=today())
			with self.assertRaises(frappe.PermissionError):
				api.list_requests()
		finally:
			frappe.set_user("Administrator")

	def test_service_request_api_lifecycle(self):
		if not (frappe.db.exists("DocType", "Customer") and frappe.db.exists("DocType", "Item")):
			self.skipTest("Requires Customer and Item DocTypes")

		customer = frappe.db.get_value("Customer", {}, "name")
		item = frappe.db.get_value("Item", {"disabled": 0}, "name")
		if not (customer and item):
			self.skipTest("Requires at least one Customer and enabled Item")

		created = api.create_request(
			customer=customer,
			item=item,
			sla_date=add_days(today(), 3),
			description="API integration test",
			priority="Medium",
		)
		self.assertTrue(created["name"])
		self.assertEqual(created["status"], "Open")

		fetched = api.get_request(created["name"])
		self.assertEqual(fetched["name"], created["name"])
		self.assertEqual(fetched["customer"], customer)

		listed = api.list_requests(status="Open", start=0, page_length=10)
		self.assertTrue(any(row["name"] == created["name"] for row in listed))

		updated = api.update_status(created["name"], "In Progress")
		self.assertEqual(updated["status"], "In Progress")

		try:
			frappe.set_user("Guest")
			with self.assertRaises(frappe.PermissionError):
				api.get_request(created["name"])
			with self.assertRaises(frappe.PermissionError):
				api.update_status(created["name"], "Resolved")
		finally:
			frappe.set_user("Administrator")
