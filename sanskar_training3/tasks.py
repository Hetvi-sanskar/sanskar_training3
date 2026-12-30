import frappe
from frappe.utils import today


def queue_overdue_alerts():
    names = frappe.get_all(
        "Service Request",
        filters={
            "sla_date": ["<", today()],
            "status": ["not in", ["Completed", "Closed", "Cancelled"]],
            "docstatus": ["<", 2],
        },
        pluck="name",
    )
    for name in names:
        frappe.enqueue(
            "sanskar_training3.tasks.send_overdue_alert",
            queue="short",
            timeout=120,
            job_id=f"sr-overdue-{name}",
            deduplicate=True,
            sr_name=name,
        )


def send_overdue_alert(sr_name):
    doc = frappe.get_doc("Service Request", sr_name, for_update=True)
    if str(doc.overdue_alerted_on) == today():
        return  # already alerted today

    if doc.status in ("Completed", "Closed", "Cancelled") or doc.docstatus == 2:
        return

    # assigned_to holds an Employee ID, but ToDo needs a User
    user = None
    if doc.assigned_to:
        user = frappe.db.get_value("Employee", doc.assigned_to, "user_id")
    if not user:
        user = doc.owner if doc.owner != "Guest" else "Administrator"

    frappe.get_doc({
        "doctype": "ToDo",
        "allocated_to": user,
        "reference_type": "Service Request",
        "reference_name": doc.name,
        "description": f"Service Request {doc.name} is overdue",
    }).insert(ignore_permissions=True)

    doc.db_set("overdue_alerted_on", today(), update_modified=False)
