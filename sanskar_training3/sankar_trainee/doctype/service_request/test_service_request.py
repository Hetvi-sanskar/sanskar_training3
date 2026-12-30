import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import add_days, today

from sanskar_training3.patches.v1_0.set_default_priority import execute

IGNORE_TEST_RECORD_DEPENDENCIES = ["Customer", "Item", "Employee", "User"]


class IntegrationTestServiceRequest(IntegrationTestCase):
    def setUp(self):
        self.customer = frappe.db.get_value("Customer", {"disabled": 0})
        self.item = frappe.db.get_value("Item", {"disabled": 0, "has_variants": 0})

    def tearDown(self):
        frappe.db.rollback()

    def make_request(self, **kwargs):
        data = {
            "doctype": "Service Request",
            "customer": self.customer,
            "item": self.item,
            "request_date": today(),
            "sla_date": add_days(today(), 2),
            "priority": "Medium",
        }
        data.update(kwargs)
        return frappe.get_doc(data)

    def test_create_request(self):
        doc = self.make_request().insert()
        self.assertTrue(frappe.db.exists("Service Request", doc.name))

    def test_customer_is_mandatory(self):
        with self.assertRaises(frappe.MandatoryError):
            self.make_request(customer=None).insert()

    def test_invalid_item_link(self):
        with self.assertRaises(frappe.LinkValidationError):
            self.make_request(item="NO-SUCH-ITEM").insert()

    def test_high_priority_needs_assignee(self):
        with self.assertRaises(frappe.ValidationError):
            self.make_request(priority="High").insert()

    def test_guest_cannot_delete(self):
        self.assertFalse(
            frappe.has_permission("Service Request", "delete", user="Guest")
        )

    def test_priority_patch_is_idempotent(self):
        doc = self.make_request().insert()
        frappe.db.set_value("Service Request", doc.name, "priority", "")
        execute()
        execute()
        self.assertEqual(
            frappe.db.get_value("Service Request", doc.name, "priority"), "Medium"
        )
