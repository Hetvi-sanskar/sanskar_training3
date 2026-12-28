import frappe

HIGHER = {"SR Supervisor", "SR Manager", "SR Head", "System Manager", "Service API"}

def sees_all(user):
    return bool(HIGHER & set(frappe.get_roles(user)))

def my_employee(user):
    return frappe.db.get_value("Employee", {"user_id": user}, "name")

def sr_query(user=None, doctype=None):
    user = user or frappe.session.user
    if sees_all(user):
        return ""
    cond = f"`tabService Request`.owner = {frappe.db.escape(user)}"
    emp = my_employee(user)
    if emp:
        cond += f" or `tabService Request`.assigned_to = {frappe.db.escape(emp)}"
    return f"({cond})"

def sr_has_permission(doc, ptype=None, user=None):
    user = user or frappe.session.user
    if sees_all(user) or ptype == "create" or doc.owner == user:
        return True
    emp = my_employee(user)
    return bool(emp and doc.assigned_to == emp)