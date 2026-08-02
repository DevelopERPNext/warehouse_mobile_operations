import frappe
from frappe.model.document import Document


class WarehouseDeliveryRequestOperations(Document):
	def validate(self):
		self._validate_customer()
		self._validate_items()
		self._validate_sales_order()
		self._calculate_totals()
		self._set_item_defaults()

	def on_submit(self):
		self._generate_delivery_note()

	def on_cancel(self):
		self._cancel_linked_delivery_note()

	def _validate_customer(self):
		if not self.customer:
			frappe.throw("Customer is required")

	def _validate_items(self):
		if not self.get("items"):
			frappe.throw("At least one item is required")

		for item in self.items:
			if item.qty <= 0:
				frappe.throw(f"Quantity must be > 0 for item {item.item_code}")
			if item.rate < 0:
				frappe.throw(f"Rate must be >= 0 for item {item.item_code}")
			item.amount = item.qty * item.rate

			batch = frappe.db.get_value(
				"Batch",
				{"name": item.batch_no, "item": item.item_code, "disabled": 0},
				"name",
			)
			if not batch:
				frappe.throw(f"Batch {item.batch_no} does not exist or is disabled for item {item.item_code}")

	def _validate_sales_order(self):
		if not self.against_sales_order:
			return

		so = frappe.get_doc("Sales Order", self.against_sales_order)
		if so.docstatus != 1:
			frappe.throw(f"Sales Order {self.against_sales_order} is not submitted")
		if so.customer != self.customer:
			frappe.throw(f"Sales Order {self.against_sales_order} does not belong to customer {self.customer}")
		if so.status in ("Closed", "Cancelled", "Completed"):
			frappe.throw(f"Sales Order {self.against_sales_order} is {so.status}")

	def _calculate_totals(self):
		items = self.get("items") or []
		self.total_qty = sum(item.qty for item in items)
		self.grand_total = sum(item.amount for item in items)

	def _set_item_defaults(self):
		for item in self.items:
			if not item.warehouse:
				item.warehouse = self.warehouse

	def _generate_delivery_note(self):
		settings = frappe.get_single("WMO Settings")
		dn = frappe.new_doc("Delivery Note")
		dn.company = self.company
		dn.customer = self.customer
		dn.posting_date = self.posting_date
		dn.posting_time = self.posting_time

		if self.against_sales_order:
			dn.against_sales_order = self.against_sales_order

		for item in self.items:
			dn.append("items", {
				"item_code": item.item_code,
				"item_name": item.item_name,
				"batch_no": item.batch_no,
				"qty": item.qty,
				"uom": item.uom,
				"warehouse": item.warehouse,
				"rate": item.rate,
				"amount": item.amount,
				"against_sales_order": self.against_sales_order or None,
			})

		if settings.set_omsteel_flags_on_generated_docs:
			if dn.meta.has_field("omsteel_test_001_checked"):
				dn.db_set("omsteel_test_001_checked", 1)
			if dn.meta.has_field("omsteel_quality_check_passed"):
				dn.db_set("omsteel_quality_check_passed", 1)

		dn.wmo_wdro_reference = self.name
		dn.flags.ignore_permissions = True
		dn.insert()

		if settings.auto_submit_generated_docs:
			dn.submit()

		self.db_set("linked_delivery_note", dn.name)

	def _cancel_linked_delivery_note(self):
		if not self.linked_delivery_note:
			return

		settings = frappe.get_single("WMO Settings")
		if not settings.cancel_linked_on_cancel:
			return

		try:
			dn = frappe.get_doc("Delivery Note", self.linked_delivery_note)
			if dn.docstatus == 1:
				dn.cancel()
		except Exception as e:
			frappe.throw(f"Failed to cancel linked Delivery Note: {str(e)}")
