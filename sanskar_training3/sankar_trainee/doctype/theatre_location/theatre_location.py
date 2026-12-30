# Copyright (c) 2026, Frappe Technologies and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class TheatreLocation(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		is_group: DF.Check
		lft: DF.Int
		location_name: DF.Data | None
		old_parent: DF.Link | None
		parent_theatre_location: DF.Link | None
		rgt: DF.Int
	# end: auto-generated types

	pass
