# your_app/your_app/doctype/invitation_code/invitation_code.py

import frappe

def has_permission(doc, ptype, user):
    user = user or frappe.session.user

    # Admin override
    if "LMS Administrator" in frappe.get_roles(user):
        return True

    # Invitation Manager full access
    if "Invitation Manager" in frappe.get_roles(user):
        return True

    # Instructor rule
    if "LMS Instructor" in frappe.get_roles(user):
        if not doc.course:
            return False

        course_owner = frappe.db.get_value("Course", doc.course, "owner_instructor")
        return course_owner == user

    # Students blocked automatically
    return False

