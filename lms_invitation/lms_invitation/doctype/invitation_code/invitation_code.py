# Copyright (c) 2026, Abdurhman Alkhaldi and contributors
# For license information, please see license.txt

import secrets
import string

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate


class InvitationCode(Document):
    # begin: auto-generated types
    # This code is auto-generated. Do not modify anything in this block.

    from typing import TYPE_CHECKING

    if TYPE_CHECKING:
        from frappe.types import DF

        code: DF.Data | None
        course: DF.Link
        status: DF.Literal["Available", "Used", "Expired"]
        valid_until: DF.Date
    # end: auto-generated types

    _DOCTYPE_NAME = "Invitation Code"

    def autoname(self):
        code = self.generate_unique_code()
        self.code = code
        self.name = code

    def validate(self):
        self.validate_valid_until()

    def generate_unique_code(self):
        alphabet = string.ascii_uppercase + string.digits

        while True:
            code = "".join(
                secrets.choice(alphabet)
                for _ in range(8)
            )

            if not frappe.db.exists("Invitation Code", code):
                return code

    def validate_valid_until(self):
        if (
            self.is_new()
            and self.valid_until
            and getdate(self.valid_until) < getdate()
        ):
            frappe.throw(
                _("Valid Until cannot be in the past.")
            )


# =========================================================
# 🔐 PERMISSION LOGIC
# =========================================================

def has_permission(doc, ptype, user):
    user = user or frappe.session.user
    roles = frappe.get_roles(user)

    # ----------------------------
    # LMS Administrator → full access
    # ----------------------------
    if "LMS Administrator" in roles:
        return True

    # ----------------------------
    # Invitation Manager → full access (CRUD + read courses)
    # ----------------------------
    if "Invitation Manager" in roles:
        return True

    # ----------------------------
    # LMS Instructor → restricted access
    # Only read Invitation Codes for courses they own
    # ----------------------------
    if "LMS Instructor" in roles:

        # Only allow READ
        if ptype != "read":
            return False

        if not doc:
            return False

        if not doc.course:
            return False

        course_owner = frappe.db.get_value(
            "Course",
            doc.course,
            "owner_instructor"
        )

        return course_owner == user

    # ----------------------------
    # LMS Student → no access
    # ----------------------------
    if "LMS Student" in roles:
        return False

    # Default deny
    return False


def permission_query_conditions(user):
    """
    Optimizes list view filtering for Invitation Code
    """

    roles = frappe.get_roles(user)

    # Admins + Invitation Manager see everything
    if (
        "LMS Administrator" in roles
        or "Invitation Manager" in roles
    ):
        return None

    # Instructor → only their courses
    if "LMS Instructor" in roles:
        courses = frappe.db.sql(
            """
            SELECT name
            FROM `tabCourse`
            WHERE owner_instructor = %s
        """,
            user,
        )

        course_list = [f"'{c[0]}'" for c in courses]

        if not course_list:
            return "1=0"

        return f"`tabInvitation Code`.course IN ({','.join(course_list)})"

    # Students → no access
    if "LMS Student" in roles:
        return "1=0"

    return None
