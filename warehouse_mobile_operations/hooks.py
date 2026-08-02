app_name = "warehouse_mobile_operations"
app_title = "Warehouse Mobile Operations"
app_publisher = "Khattab"
app_description = "Mobile-first PWA for warehouse keepers"
app_email = "khattab@example.com"
app_license = "mit"
app_url = "/wmo"

required_apps = ["erpnext"]

website_route_rules = [
	{"from_route": "/wmo", "to_route": "wmo"},
	{"from_route": "/wmo/<path:app_path>", "to_route": "wmo"},
]

fixtures = ["Custom Field"]

after_install = "warehouse_mobile_operations.install.after_install"
