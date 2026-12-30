import frappe
from frappe.rate_limiter import rate_limit

DOCTYPE = "Service Request"
LIST_FIELDS = ["name", "customer", "item", "status", "priority", "sla_date", "modified"]


@frappe.whitelist(methods=["POST"])
def create_request(
	customer: str,
	item: str,
	sla_date: str,
	description: str = "",
	priority: str = "Medium",
	assigned_to: str | None = None,
	status: str = "Open",
):
	"""Create a Service Request after checking create permission."""
	frappe.has_permission(DOCTYPE, "create", throw=True)
	doc_data = {
		"doctype": DOCTYPE,
		"customer": customer,
		"item": item,
		"sla_date": sla_date,
		"description": description,
		"priority": priority,
		"status": status,
	}
	if assigned_to:
		doc_data["assigned_to"] = assigned_to

	doc = frappe.get_doc(doc_data)
	doc.insert()
	return {"name": doc.name, "status": doc.status}


@frappe.whitelist(methods=["GET"])
def get_request(name: str):
	"""Fetch a single Service Request after checking document-level read permission."""
	doc = frappe.get_doc(DOCTYPE, name)
	doc.check_permission("read")
	doc.apply_fieldlevel_read_permissions()
	return doc.as_dict()


@frappe.whitelist(methods=["GET"])
def list_requests(
	status: str | None = None,
	priority: str | None = None,
	start: int = 0,
	page_length: int = 20,
):
	"""List Service Requests with optional status/priority filters and pagination."""
	frappe.has_permission(DOCTYPE, "read", throw=True)
	filters = {}
	if status:
		filters["status"] = status
	if priority:
		filters["priority"] = priority

	return frappe.get_list(
		DOCTYPE,
		filters=filters,
		fields=LIST_FIELDS,
		order_by="modified desc",
		limit_start=max(start, 0),
		limit_page_length=min(max(page_length, 1), 100),
	)


@frappe.whitelist(methods=["POST"])
def update_status(name: str, status: str):
	"""Update Service Request status after checking document-level write permission."""
	doc = frappe.get_doc(DOCTYPE, name)
	doc.check_permission("write")
	doc.status = status
	doc.save()
	return {"name": doc.name, "status": doc.status}


@frappe.whitelist(allow_guest=True, methods=["GET"])
@rate_limit(limit=5, seconds=60)
def ping():
	"""Public health-check endpoint rate-limited to 5 requests per 60 seconds per IP."""
	return "Service Request API is up"
