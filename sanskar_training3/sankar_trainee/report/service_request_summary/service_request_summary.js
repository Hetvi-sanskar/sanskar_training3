frappe.query_reports["Service Request Summary"] = {
    filters: [
        {
            fieldname: "from_date",
            label: __("From Date"),
            fieldtype: "Date",
            default: frappe.datetime.add_months(frappe.datetime.get_today(), -1)
        },
        {
            fieldname: "to_date",
            label: __("To Date"),
            fieldtype: "Date",
            default: frappe.datetime.get_today()
        },
        {
            fieldname: "status",
            label: __("Status"),
            fieldtype: "Select",
            options: [""]
        }
    ],

    onload: function (report) {
        frappe.model.with_doctype("Service Request", () => {
            const field = frappe.meta.get_docfield("Service Request", "status");
            const filter = report.get_filter("status");
            filter.df.options = [""].concat(field.options.split("\n").filter(Boolean));
            filter.refresh();
        });
    }
};