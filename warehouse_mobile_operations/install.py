import frappe
from frappe.permissions import add_permission, update_permission_property


def after_install():
	create_wmo_user_role()
	setup_docperms()


def create_wmo_user_role():
	if not frappe.db.exists("Role", "WMO User"):
		frappe.get_doc({"doctype": "Role", "role_name": "WMO User"}).insert()


def setup_docperms():
	doctypes = [
		"Warehouse Transfer Request Operations",
		"Warehouse Delivery Request Operations",
	]
	for dt in doctypes:
		add_permission(dt, "WMO User", 0)
		for perm in ["read", "write", "create", "submit", "cancel", "report"]:
			update_permission_property(dt, "WMO User", 0, perm, 1)

	stock_doctypes = [
		("Stock Entry", ["read", "write", "create", "submit", "cancel"]),
		("Delivery Note", ["read", "write", "create", "submit", "cancel"]),
	]
	for dt, perms in stock_doctypes:
		add_permission(dt, "WMO User", 0)
		for perm in perms:
			update_permission_property(dt, "WMO User", 0, perm, 1)

	update_permission_property("WMO Settings", "WMO User", 0, "read", 1)
