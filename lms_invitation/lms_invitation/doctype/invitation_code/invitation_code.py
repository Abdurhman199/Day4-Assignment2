# Copyright (c) 2026, Abdurhman Alkhaldi and contributors
# For license information, please see license.txt

# import frappe
from frappe.model.document import Document


class InvitationCode(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF

		code: DF.Data | None
		course: DF.Link | None
		status: DF.Literal["Available", "Used", "Expired"]
	# end: auto-generated types

	_DOCTYPE_NAME = "Invitation Code"
