import frappe
from frappe.model.document import Document


class WarehouseTransferRequestOperations(Document):
	def validate(self):
		self._validate_warehouses()
		self._validate_items()
		self._calculate_totals()
		self._set_item_defaults()

	def on_submit(self):
		self._generate_stock_entry()

	def on_cancel(self):
		self._cancel_linked_stock_entry()

	def _validate_warehouses(self):
		if self.from_warehouse == self.to_warehouse:
			frappe.throw("Source and target warehouses must be different")

	def _validate_items(self):
		if not self.get("items"):
			frappe.throw("At least one item is required")

		for item in self.items:
			if item.qty <= 0:
				frappe.throw(f"Quantity must be > 0 for item {item.item_code}")
			if not item.batch_no:
				frappe.throw(f"Batch is required for item {item.item_code}")

			batch = frappe.db.get_value(
				"Batch",
				{"name": item.batch_no, "item": item.item_code, "disabled": 0},
				"name",
			)
			if not batch:
				frappe.throw(f"Batch {item.batch_no} does not exist or is disabled for item {item.item_code}")

	def _calculate_totals(self):
		self.total_qty = sum(item.qty for item in self.items) if self.items else 0

	def _set_item_defaults(self):
		for item in self.items:
			if not item.s_warehouse:
				item.s_warehouse = self.from_warehouse
			if not item.t_warehouse:
				item.t_warehouse = self.to_warehouse

	def _generate_stock_entry(self):
		settings = frappe.get_single("WMO Settings")
		se = frappe.new_doc("Stock Entry")
		se.stock_entry_type = "Material Transfer"
		se.company = self.company
		se.posting_date = self.posting_date
		se.posting_time = self.posting_time

		for item in self.items:
			se.append("items", {
				"item_code": item.item_code,
				"item_name": item.item_name,
				"batch_no": item.batch_no,
				"qty": item.qty,
				"uom": item.uom,
				"s_warehouse": item.s_warehouse,
				"t_warehouse": item.t_warehouse,
				"basic_rate": 0,
			})

		if settings.set_omsteel_flags_on_generated_docs:
			if se.meta.has_field("omsteel_test_001_checked"):
				se.db_set("omsteel_test_001_checked", 1)
			if se.meta.has_field("omsteel_quality_check_passed"):
				se.db_set("omsteel_quality_check_passed", 1)

		se.wmo_wtro_reference = self.name
		se.flags.ignore_permissions = True
		se.insert()

		if settings.auto_submit_generated_docs:
			se.submit()

		self.db_set("linked_stock_entry", se.name)

	def _cancel_linked_stock_entry(self):
		if not self.linked_stock_entry:
			return

		settings = frappe.get_single("WMO Settings")
		if not settings.cancel_linked_on_cancel:
			return

		try:
			se = frappe.get_doc("Stock Entry", self.linked_stock_entry)
			if se.docstatus == 1:
				se.cancel()
		except Exception as e:
			frappe.throw(f"Failed to cancel linked Stock Entry: {str(e)}")
