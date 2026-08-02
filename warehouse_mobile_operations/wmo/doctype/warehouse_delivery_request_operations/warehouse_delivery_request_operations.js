frappe.ui.form.on("Warehouse Delivery Request Operations", {
	refresh: function (frm) {
		if (frm.doc.docstatus === 0) {
			frm.add_custom_button(__("Camera Scan"), () => {
				frm.trigger("open_camera_scanner");
			});
		}
	},

	warehouse: function (frm) {
		if (frm.doc.warehouse) {
			$.each(frm.doc.items || [], (_, item) => {
				if (!item.warehouse) {
					frappe.model.set_value(item.doctype, item.name, "warehouse", frm.doc.warehouse);
				}
			});
		}
	},

	open_camera_scanner: function (frm) {
		const d = new frappe.ui.Dialog({
			title: __("Scan Barcode"),
			fields: [
				{ fieldtype: "HTML", fieldname: "scanner_area" }
			],
			primary_action_label: __("Close"),
		});
		d.show();
	},
});
