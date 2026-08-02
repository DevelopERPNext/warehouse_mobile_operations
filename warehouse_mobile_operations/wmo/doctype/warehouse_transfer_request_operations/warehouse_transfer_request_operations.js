frappe.ui.form.on("Warehouse Transfer Request Operations", {
	refresh: function (frm) {
		if (frm.doc.docstatus === 0) {
			frm.add_custom_button(__("Camera Scan"), () => {
				frm.trigger("open_camera_scanner");
			});
		}
	},

	from_warehouse: function (frm) {
		if (frm.doc.from_warehouse) {
			$.each(frm.doc.items || [], (_, item) => {
				if (!item.s_warehouse) {
					frappe.model.set_value(item.doctype, item.name, "s_warehouse", frm.doc.from_warehouse);
				}
			});
		}
	},

	to_warehouse: function (frm) {
		if (frm.doc.to_warehouse) {
			$.each(frm.doc.items || [], (_, item) => {
				if (!item.t_warehouse) {
					frappe.model.set_value(item.doctype, item.name, "t_warehouse", frm.doc.to_warehouse);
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
