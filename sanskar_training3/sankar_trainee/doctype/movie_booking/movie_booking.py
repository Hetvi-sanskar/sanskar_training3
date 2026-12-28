# Copyright (c) 2026, Frappe Technologies and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class MovieBooking(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.sankar_trainee.doctype.booking_seat.booking_seat import BookingSeat
		from frappe.types import DF

		amended_from: DF.Link | None
		customer_name: DF.Data | None
		movie: DF.Data | None
		seats: DF.Table[BookingSeat]
		show_date: DF.Data | None
		total_amount: DF.Currency
	# end: auto-generated types

	pass
