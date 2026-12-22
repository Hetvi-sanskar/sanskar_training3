frappe.ui.form.on("ToDo", {
    refresh(frm) {
        frm.dashboard.clear_headline();
        frm.dashboard.set_headline(__("Customised by Sanskar Training"));
    }
});
