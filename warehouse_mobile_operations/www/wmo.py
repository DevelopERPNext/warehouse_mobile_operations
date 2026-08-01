import frappe
import json


def get_context(context):
	context.csrf_token = frappe.sessions.get_csrf_token()
	context.boot_data = json.dumps({
		"user": frappe.session.user,
		"full_name": frappe.db.get_value("User", frappe.session.user, "full_name") or "",
		"roles": frappe.get_roles(),
		"language": frappe.local.lang,
		"csrf_token": context.csrf_token,
	})
	context.lang = frappe.local.lang or "ar"
	context.dir = "rtl" if context.lang == "ar" else "ltr"
	return context
