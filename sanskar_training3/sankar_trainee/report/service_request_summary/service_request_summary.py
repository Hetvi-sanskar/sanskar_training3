import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
    filters = frappe._dict(filters or {})

    if filters.from_date and filters.to_date and filters.from_date > filters.to_date:
        frappe.throw(_("From Date cannot be after To Date"))

    columns = get_columns()
    data = get_data(filters)
    chart = get_chart(data)
    summary = get_summary(data)

    return columns, data, None, chart, summary


def get_columns():
    return [
        {"label": _("ID"), "fieldname": "name", "fieldtype": "Link", "options": "Service Request", "width": 160},
        {"label": _("Customer"), "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 180},
        {"label": _("Request Date"), "fieldname": "request_date", "fieldtype": "Date", "width": 120},
        {"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 120},
        {"label": _("Total"), "fieldname": "total_amount", "fieldtype": "Currency", "width": 120},
    ]


def get_data(filters):
    conditions = [["docstatus", "<", 2]]

    if filters.from_date:
        conditions.append(["request_date", ">=", filters.from_date])
    if filters.to_date:
        conditions.append(["request_date", "<=", filters.to_date])
    if filters.status:
        conditions.append(["status", "=", filters.status])

    # get_list applies user permissions; get_all does not
    return frappe.get_list(
        "Service Request",
        filters=conditions,
        fields=["name", "customer", "request_date", "status", "total_amount"],
        order_by="request_date desc",
        limit_page_length=0,
    )


def get_chart(data):
    counts = {}

    for row in data:
        status = row.status or _("Not Set")
        counts[status] = counts.get(status, 0) + 1

    return {
        "data": {
            "labels": list(counts.keys()),
            "datasets": [{"name": _("Requests"), "values": list(counts.values())}],
        },
        "type": "bar",
    }


def get_summary(data):
    total_amount = sum(flt(row.total_amount) for row in data)

    return [
        {"label": _("Total Requests"), "value": len(data), "datatype": "Int", "indicator": "Blue"},
        {"label": _("Total Amount"), "value": total_amount, "datatype": "Currency", "indicator": "Green"},
    ]