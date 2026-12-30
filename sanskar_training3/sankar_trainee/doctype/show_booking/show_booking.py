# Copyright (c) 2026, Hetvi and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.model.naming import make_autoname


class ShowBooking(Document):
	def autoname(self):
		self.name = make_autoname("SB-.YYYY.-.#####")
