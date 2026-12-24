import frappe
from frappe.utils import add_days, cint, date_diff, flt, fmt_money, getdate, today


def set_web_defaults(doc, method=None):
	if not (frappe.flags.in_web_form and doc.is_new()):
		return
	if getdate(doc.request_date) < getdate(today()):
		frappe.throw(frappe._("Request Date cannot be in the past"))
	doc.customer = "Website Customer"
	doc.item = "Website Service"
	doc.sla_date = add_days(doc.request_date, cint("3"))


def after_insert(doc, method=None):
	frappe.cache.delete_value("t19_request_count")
	frappe.publish_realtime(
		"new_service_request", {"name": doc.name}, user="Administrator", after_commit=True
	)
	if not doc.email:
		return
	try:
		message = frappe.render_template(
			"sanskar_training3/templates/emails/service_request_ack.html",
			{
				"doc": doc,
				"days_left": date_diff(doc.sla_date, today()),
				"total": fmt_money(flt(doc.total_amount), currency="INR"),
			},
		)
		frappe.sendmail(recipients=[doc.email], subject=f"Request {doc.name} received", message=message)
	except Exception:
		frappe.clear_last_message()
		frappe.log_error(title="Service Request email failed")


def clear_count(doc, method=None):
	frappe.cache.delete_value("t19_request_count")
