import frappe


def get_request_count():
	count = frappe.cache.get_value("t19_request_count")
	if count is None:
		count = frappe.db.count("Service Request")
		frappe.cache.set_value("t19_request_count", count, expires_in_sec=300)
	return count


def mask_email(value):
	if not value or "@" not in value:
		return ""
	name, domain = value.split("@", 1)
	return f"{name[:2]}***@{domain}"
