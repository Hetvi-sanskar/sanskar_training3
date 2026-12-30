frappe.ready(function () {
	frappe.web_form.validate = () => {
		const data = frappe.web_form.get_values();
		if (data.request_date && data.request_date < frappe.datetime.get_today()) {
			frappe.msgprint(__("Request Date cannot be in the past"));
			return false;
		}
		return true;
	};
});
