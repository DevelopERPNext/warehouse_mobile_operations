import frappe
from frappe import _

VALID_DOCTYPES = {
	"Warehouse Transfer Request Operations",
	"Warehouse Delivery Request Operations",
}

SEARCH_DOCTYPE_FILTERS = {
	"Warehouse": {"is_group": 0, "disabled": 0},
	"Customer": {"disabled": 0},
	"Item": {"is_stock_item": 1, "disabled": 0, "has_batch_no": 1},
	"Sales Order": {"docstatus": 1},
	"Batch": None,
	"Company": None,
	"Branch": None,
	"Mode of Payment": None,
}


def _get_wmo_settings():
	return frappe.get_single("WMO Settings")


def _get_user_default(key):
	user = frappe.get_doc("User", frappe.session.user)
	return user.get(key) or None


def _error_response(error_code, message_en, message_ar):
	frappe.local.response["http_status_code"] = 400
	return {
		"error_code": error_code,
		"message_en": message_en,
		"message_ar": message_ar,
	}


@frappe.whitelist(allow_guest=True)
def get_boot():
	settings = _get_wmo_settings()
	user = frappe.get_doc("User", frappe.session.user)
	default_company = frappe.defaults.get_user_default("company")

	defaults = {}
	if settings.use_additional_settings_defaults:
		defaults["from_warehouse"] = frappe.db.get_single_value(
			"Additional Settings", "default_from_warehouse"
		) if frappe.db.exists("DocType", "Additional Settings") else None
	defaults["company"] = default_company
	defaults["warehouse"] = frappe.db.get_value(
		"Warehouse", {"disabled": 0, "is_group": 0}, "name"
	)

	return {
		"user": frappe.session.user,
		"full_name": user.full_name,
		"roles": frappe.get_roles(),
		"language": frappe.local.lang,
		"defaults": defaults,
		"settings": {
			"restrict_to_owner": settings.restrict_to_owner,
			"merge_duplicate_scan_rows": settings.merge_duplicate_scan_rows,
			"auto_submit_generated_docs": settings.auto_submit_generated_docs,
			"cancel_linked_on_cancel": settings.cancel_linked_on_cancel,
			"set_omsteel_flags_on_generated_docs": settings.set_omsteel_flags_on_generated_docs,
			"default_scan_qty": settings.default_scan_qty,
		},
		"translations": {},
		"csrf_token": frappe.sessions.get_csrf_token(),
	}


@frappe.whitelist()
def search_link(target_doctype, txt=None, filters=None, page_length=20):
	if target_doctype not in SEARCH_DOCTYPE_FILTERS:
		return _error_response(
			"INVALID_DOCTYPE",
			f"Unsupported doctype: {target_doctype}",
			f"نوع المستند غير مدعوم: {target_doctype}",
		)

	if not frappe.has_permission(target_doctype, "read"):
		return _error_response(
			"PERMISSION_DENIED",
			"You do not have permission to read this doctype",
			"ليس لديك صلاحية لقراءة هذا النوع من المستندات",
		)

	default_filters = SEARCH_DOCTYPE_FILTERS.get(target_doctype) or {}
	if isinstance(filters, dict):
		default_filters.update(filters)

	args = {
		"doctype": target_doctype,
		"filters": default_filters,
		"page_length": page_length or 20,
	}

	if txt:
		args["query"] = txt

	if target_doctype == "Sales Order":
		args["filters"]["status"] = ["not in", ["Closed", "Cancelled", "Completed"]]

	try:
		result = frappe.get_list(**args, fields=["name", "name as label"])
		return {"data": result}
	except Exception:
		return {"data": []}


@frappe.whitelist()
def scan_batch(barcode, context=None):
	if not barcode:
		return _error_response(
			"BATCH_NOT_FOUND",
			"Batch not found",
			"الباتش غير موجود",
		)

	batch = frappe.db.get_value("Batch", {"batch_id": barcode, "disabled": 0}, "*", as_dict=True)
	if not batch:
		return _error_response(
			"BATCH_NOT_FOUND",
			"Batch not found",
			"الباتش غير موجود",
		)

	if batch.disabled:
		return _error_response(
			"BATCH_DISABLED",
			"Batch is disabled",
			"الباتش غير مفعل",
		)

	item = frappe.db.get_value("Item", batch.item, ["disabled", "is_stock_item", "has_batch_no", "item_name", "stock_uom"], as_dict=True)
	if not item:
		return _error_response(
			"ITEM_NOT_FOUND",
			"Item not found",
			"الصنف غير موجود",
		)

	if item.disabled:
		return _error_response(
			"ITEM_DISABLED",
			"Item is disabled",
			"الصنف غير مفعل",
		)

	if not item.is_stock_item:
		return _error_response(
			"ITEM_NOT_STOCK",
			"Item is not a stock item",
			"الصنف ليس صنف مخزون",
		)

	if not item.has_batch_no:
		return _error_response(
			"ITEM_NO_BATCH",
			"Item does not support batch tracking",
			"الصنف لا يدعم تتبع الباتشات",
		)

	context = context or {}
	doctype = context.get("doctype", "")
	preferred_warehouse = context.get("from_warehouse") or context.get("warehouse")

	warehouse_qty = frappe.db.sql("""
		SELECT warehouse, actual_qty
		FROM `tabStock Ledger Entry`
		WHERE item_code = %s AND batch_no = %s AND actual_qty > 0
		ORDER BY actual_qty DESC
	""", (batch.item, barcode), as_dict=True)

	if not warehouse_qty:
		return _error_response(
			"NO_STOCK",
			"No stock available for this batch in any warehouse",
			"لا يوجد مخزون متاح لهذا الباتش في أي مستودع",
		)

	resolved_warehouse = None
	for wq in warehouse_qty:
		if wq.warehouse == preferred_warehouse:
			resolved_warehouse = preferred_warehouse
			break

	if not resolved_warehouse:
		resolved_warehouse = warehouse_qty[0].warehouse

	available_qty = sum(wq.actual_qty for wq in warehouse_qty if wq.warehouse == resolved_warehouse) if resolved_warehouse else warehouse_qty[0].actual_qty

	return {
		"batch_no": barcode,
		"item_code": batch.item,
		"item_name": item.item_name,
		"uom": item.stock_uom,
		"warehouse": resolved_warehouse,
		"available_qty": available_qty,
	}


@frappe.whitelist()
def list_documents(doctype, status=None, search=None, page=1, page_length=20):
	_validate_doctype(doctype)

	settings = _get_wmo_settings()
	filters = {}

	if status:
		docstatus_map = {"Draft": 0, "Submitted": 1, "Cancelled": 2}
		if status in docstatus_map:
			filters["docstatus"] = docstatus_map[status]

	if settings.restrict_to_owner:
		filters["owner"] = frappe.session.user

	if search:
		filters["name"] = ["like", f"%{search}%"]

	page = int(page)
	page_length = int(page_length)
	limit_start = (page - 1) * page_length

	if not frappe.has_permission(doctype, "read"):
		return _error_response(
			"PERMISSION_DENIED",
			"You do not have permission",
			"ليس لديك صلاحية",
		)

	data = frappe.get_list(
		doctype,
		filters=filters,
		fields=["name", "docstatus", "posting_date", "total_qty"],
		limit_start=limit_start,
		limit_page_length=page_length,
		order_by="creation desc",
	)

	total = frappe.db.count(doctype, filters=filters)

	result = []
	for d in data:
		status_label = {0: "Draft", 1: "Submitted", 2: "Cancelled"}.get(d.docstatus, "Draft")
		linked_doc = None
		if doctype == "Warehouse Transfer Request Operations":
			linked_doc = frappe.db.get_value(doctype, d.name, "linked_stock_entry")
		elif doctype == "Warehouse Delivery Request Operations":
			linked_doc = frappe.db.get_value(doctype, d.name, "linked_delivery_note")

		result.append({
			"name": d.name,
			"status": status_label,
			"posting_date": str(d.posting_date) if d.posting_date else None,
			"total_qty": d.total_qty,
			"linked_doc": linked_doc,
		})

	return {"data": result, "total": total}


@frappe.whitelist()
def get_document(doctype, name):
	_validate_doctype(doctype)

	if not frappe.has_permission(doctype, "read", doc=name):
		return _error_response(
			"PERMISSION_DENIED",
			"You do not have permission to access this document",
			"ليس لديك صلاحية للوصول إلى هذا المستند",
		)

	try:
		doc = frappe.get_doc(doctype, name)
	except frappe.DoesNotExistError:
		return _error_response(
			"NOT_FOUND",
			"Document not found",
			"المستند غير موجود",
		)

	settings = _get_wmo_settings()
	if settings.restrict_to_owner and doc.owner != frappe.session.user and "System Manager" not in frappe.get_roles():
		return _error_response(
			"PERMISSION_DENIED",
			"You are not the owner of this document",
			"أنت لست مالك هذا المستند",
		)

	result = doc.as_dict()
	result["can_edit"] = doc.docstatus == 0 and frappe.has_permission(doctype, "write", doc=doc)
	result["can_submit"] = doc.docstatus == 0 and frappe.has_permission(doctype, "submit", doc=doc)
	result["can_cancel"] = doc.docstatus == 1 and frappe.has_permission(doctype, "cancel", doc=doc)

	linked_doc_field = "linked_stock_entry" if doctype == "Warehouse Transfer Request Operations" else "linked_delivery_note"
	linked_doc = doc.get(linked_doc_field)
	if linked_doc:
		try:
			linked = frappe.get_doc(
				"Stock Entry" if doctype == "Warehouse Transfer Request Operations" else "Delivery Note",
				linked_doc,
			)
			result["linked_doc_status"] = linked.docstatus
		except Exception:
			result["linked_doc_status"] = None

	return result


@frappe.whitelist()
def create_document(doctype, payload):
	_validate_doctype(doctype)

	if not frappe.has_permission(doctype, "create"):
		return _error_response(
			"PERMISSION_DENIED",
			"You do not have permission to create this document",
			"ليس لديك صلاحية لإنشاء هذا المستند",
		)

	try:
		doc = frappe.get_doc({"doctype": doctype, **payload})
		doc.flags.ignore_permissions = True
		doc.insert()
		return doc.as_dict()
	except frappe.ValidationError as e:
		return _error_response(
			"VALIDATION_ERROR",
			str(e),
			str(e),
		)


@frappe.whitelist()
def update_document(doctype, name, payload):
	_validate_doctype(doctype)

	try:
		doc = frappe.get_doc(doctype, name)
	except frappe.DoesNotExistError:
		return _error_response(
			"NOT_FOUND",
			"Document not found",
			"المستند غير موجود",
		)

	if doc.docstatus != 0:
		return _error_response(
			"NOT_EDITABLE",
			"Document is not in Draft state",
			"المستند ليس في حالة مسودة",
		)

	if not frappe.has_permission(doctype, "write", doc=doc):
		return _error_response(
			"PERMISSION_DENIED",
			"You do not have permission to update this document",
			"ليس لديك صلاحية لتحديث هذا المستند",
		)

	try:
		doc.update(payload)
		doc.flags.ignore_permissions = True
		doc.save()
		return doc.as_dict()
	except frappe.ValidationError as e:
		return _error_response(
			"VALIDATION_ERROR",
			str(e),
			str(e),
		)


@frappe.whitelist()
def submit_document(doctype, name):
	_validate_doctype(doctype)

	try:
		doc = frappe.get_doc(doctype, name)
	except frappe.DoesNotExistError:
		return _error_response(
			"NOT_FOUND",
			"Document not found",
			"المستند غير موجود",
		)

	if not frappe.has_permission(doctype, "submit", doc=doc):
		return _error_response(
			"PERMISSION_DENIED",
			"You do not have permission to submit this document",
			"ليس لديك صلاحية لاعتماد هذا المستند",
		)

	try:
		doc.submit()
		result = {"doc": doc.as_dict(), "generated": None}

		if doctype == "Warehouse Transfer Request Operations" and doc.linked_stock_entry:
			result["generated"] = {
				"doctype": "Stock Entry",
				"name": doc.linked_stock_entry,
			}
		elif doctype == "Warehouse Delivery Request Operations" and doc.linked_delivery_note:
			result["generated"] = {
				"doctype": "Delivery Note",
				"name": doc.linked_delivery_note,
			}

		return result
	except frappe.ValidationError as e:
		return _error_response(
			"GENERATION_FAILED",
			str(e),
			str(e),
		)


@frappe.whitelist()
def cancel_document(doctype, name):
	_validate_doctype(doctype)

	try:
		doc = frappe.get_doc(doctype, name)
	except frappe.DoesNotExistError:
		return _error_response(
			"NOT_FOUND",
			"Document not found",
			"المستند غير موجود",
		)

	if not frappe.has_permission(doctype, "cancel", doc=doc):
		return _error_response(
			"PERMISSION_DENIED",
			"You do not have permission to cancel this document",
			"ليس لديك صلاحية لإلغاء هذا المستند",
		)

	if doc.docstatus == 2:
		return _error_response(
			"ALREADY_CANCELLED",
			"Document already cancelled",
			"المستند ملغي بالفعل",
		)

	try:
		linked_info = None
		linked_doctype = "Stock Entry" if doctype == "Warehouse Transfer Request Operations" else "Delivery Note"
		linked_field = "linked_stock_entry" if doctype == "Warehouse Transfer Request Operations" else "linked_delivery_note"
		linked_name = doc.get(linked_field)

		settings = _get_wmo_settings()
		if linked_name and settings.cancel_linked_on_cancel:
			try:
				linked_doc = frappe.get_doc(linked_doctype, linked_name)
				if linked_doc.docstatus == 1:
					linked_doc.cancel()
					linked_info = {
						"doctype": linked_doctype,
						"name": linked_name,
						"cancelled": True,
						"message": f"Linked document {linked_name} cancelled",
					}
				else:
					linked_info = {
						"doctype": linked_doctype,
						"name": linked_name,
						"cancelled": False,
						"message": f"Linked document {linked_name} is not submitted",
					}
			except Exception as e:
				return _error_response(
					"CANCEL_FAILED",
					f"Linked document {linked_name} cannot be cancelled: {str(e)}",
					f"لا يمكن إلغاء المستند المرتبط {linked_name}: {str(e)}",
				)

		doc.cancel()
		return {
			"doc": doc.as_dict(),
			"linked": linked_info,
		}
	except frappe.ValidationError as e:
		return _error_response(
			"CANCEL_FAILED",
			str(e),
			str(e),
		)


@frappe.whitelist()
def get_item_price(item_code, customer, company, price_list=None, posting_date=None):
	if not frappe.db.exists("Item", item_code):
		return _error_response(
			"ITEM_NOT_FOUND",
			"Item not found or inactive",
			"الصنف غير موجود أو غير مفعل",
		)

	if not frappe.db.exists("Customer", customer):
		return _error_response(
			"CUSTOMER_NOT_FOUND",
			"Customer not found",
			"العميل غير موجود",
		)

	if not price_list:
		customer_price_list = frappe.db.get_value(
			"Customer", customer, "default_price_list"
		)
		price_list = customer_price_list or frappe.db.get_single_value(
			"Selling Settings", "selling_price_list"
		)

	rate = frappe.db.get_value(
		"Item Price",
		{
			"item_code": item_code,
			"price_list": price_list,
			"customer": customer,
			"valid_from": ("<=", posting_date or frappe.utils.today()),
		},
		"price_list_rate",
		order_by="valid_from desc",
	)

	if not rate:
		rate = frappe.db.get_value(
			"Item Price",
			{
				"item_code": item_code,
				"price_list": price_list,
				"customer": ("is", "not set"),
				"valid_from": ("<=", posting_date or frappe.utils.today()),
			},
			"price_list_rate",
			order_by="valid_from desc",
		)

	uom = frappe.db.get_value("Item", item_code, "stock_uom")

	return {
		"rate": rate or 0,
		"currency": frappe.db.get_value("Company", company, "default_currency") or "SAR",
		"price_list": price_list,
		"uom": uom,
	}


def _validate_doctype(doctype):
	if doctype not in VALID_DOCTYPES:
		frappe.throw(
			_("Invalid doctype: {0}. Must be WTRO or WDRO.").format(doctype),
			exc=_error_response(
				"INVALID_DOCTYPE",
				f"Invalid doctype: {doctype}",
				f"نوع مستند غير صالح: {doctype}",
			),
		)
