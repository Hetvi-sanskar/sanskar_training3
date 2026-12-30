# Copyright (c) 2026, Hetvi and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_days, flt, getdate, today


class ServiceRequest(Document):
	def before_validate(self):
		# fill a default before the checks run
		if not self.request_date:
			self.request_date = today()

		# Task 19: the public form does not ask for these mandatory fields
		if frappe.flags.in_web_form and self.is_new():
			if getdate(self.request_date) < getdate(today()):
				frappe.throw(_("Request Date cannot be in the past"))
			self.customer = "Website Customer"
			self.item = "Website Service"
			self.sla_date = add_days(self.request_date, 3)

	def validate(self):
		# Task 13 rules
		if self.sla_date and self.request_date and getdate(self.sla_date) < getdate(self.request_date):
			frappe.throw(_("SLA Date cannot be before Request Date"))
		for row in self.spare_parts:
			if flt(row.qty) <= 0 or flt(row.rate) < 0:
				frappe.throw(_("Qty must be above 0 and Rate cannot be negative"))
			row.amount = flt(row.qty) * flt(row.rate)

		# Task 17: parent total from child rows
		self.total_amount = sum(row.amount for row in self.spare_parts)

		# Task 14 rules
		self.validate_priority_needs_assignee()
		self.validate_status_flow()

	def validate_priority_needs_assignee(self):
		if self.priority == "High" and not self.assigned_to:
			frappe.throw(_("High priority requests must be assigned to someone"))

	def validate_status_flow(self):
		old = self.get_doc_before_save()
		if old and old.status == "In Progress" and self.status == "Open":
			frappe.throw(_("Status cannot go back from In Progress to Open"))

	def before_save(self):
		# last step before the database write
		frappe.logger("sanskar_training3").info(f"Saving Service Request {self.name}")

	def after_insert(self):
		# runs only once, when the document is first created
		frappe.msgprint(_("Service Request {0} created").format(self.name))

		# Task 19: cache, realtime, email
		frappe.cache.delete_value("t19_request_count")
		frappe.publish_realtime(
			"new_service_request",
			{"name": self.name},
			user="Administrator",
			after_commit=True,
		)
		self.send_acknowledgement()

	def send_acknowledgement(self):
		if not self.email:
			return
		try:
			message = frappe.render_template(
				"sanskar_training3/templates/emails/service_request_ack.html",
				{"doc": self},
			)
			frappe.sendmail(
				recipients=[self.email],
				subject=_("Request {0} received").format(self.name),
				message=message,
			)
		except Exception:
			frappe.clear_last_message()
			frappe.log_error(title="Service Request email failed")

	def on_update(self):
		# runs after every successful save
		if self.has_value_changed("status"):
			frappe.logger("sanskar_training3").info(f"{self.name} is now {self.status}")

	def before_submit(self):
		if not self.assigned_to:
			frappe.throw(_("Assign the request to an Employee before submitting"))

	def on_submit(self):
		frappe.msgprint(_("Service Request {0} submitted").format(self.name))

	def on_cancel(self):
		frappe.msgprint(_("Service Request {0} cancelled").format(self.name))

	def on_trash(self):
		frappe.cache.delete_value("t19_request_count")
