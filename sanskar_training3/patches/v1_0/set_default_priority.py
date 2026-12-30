import frappe


def execute():
    names = frappe.get_all(
        "Service Request",
        filters={"priority": ["is", "not set"]},
        pluck="name",
    )
    for name in names:
        frappe.db.set_value(
            "Service Request", name, "priority", "Medium", update_modified=False
        )
