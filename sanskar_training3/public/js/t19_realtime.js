$(document).on("app_ready", () => {
	frappe.realtime.on("new_service_request", (data) => {
		frappe.show_alert({ message: __("New Service Request: {0}", [data.name]), indicator: "green" }, 10);
	});
});
