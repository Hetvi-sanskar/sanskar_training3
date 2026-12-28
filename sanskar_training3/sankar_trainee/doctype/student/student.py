# Copyright (c) 2026, Frappe Technologies and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class Student(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.sankar_trainee.doctype.parents_info.parents_info import ParentsINFO
		from frappe.types import DF

		deapartment: DF.Text | None
		name1: DF.Data | None
		parentinfo: DF.Table[ParentsINFO]
	# end: auto-generated types

	pass
