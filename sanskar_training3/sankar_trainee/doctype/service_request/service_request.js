// Copyright (c) 2026, Hetvi and contributors
// For license information, please see license.txt

frappe.ui.form.on("Service Request", {
    setup(frm) {
        frm.set_query("assigned_to", () => ({ filters: { status: "Active" } }));
        frm.set_query("item", () => ({ filters: { disabled: 0 } }));
        frm.set_query("item", "spare_parts", () => ({ filters: { disabled: 0 } }));
    },

    onload(frm) {
        if (frm.is_new() && !frm.doc.request_date) {
            frm.set_value("request_date", frappe.datetime.get_today());
        }
    },

    refresh(frm) {
        frm.trigger("toggle_fields");
        frm.set_df_property("sla_date", "description", __("Set from priority"));

        if (frm.is_new()) return;

        frm.add_custom_button(__("Open Requests"), () => {
            if (!frm.doc.customer) {
                frappe.msgprint(__("Select a customer first"));
                return;
            }
            frappe.call({
                method: "frappe.client.get_count",
                args: {
                    doctype: "Service Request",
                    filters: {
                        customer: frm.doc.customer,
                        status: ["in", ["Open", "In Progress"]]
                    }
                },
                callback(r) {
                    frappe.msgprint(__("Open requests: {0}", [r.message]));
                }
            });
        });

        frm.add_custom_button(__("Reload"), () => frm.reload_doc());

        if (frm.doc.docstatus !== 0) return;

        if (frm.doc.status === "Open") {
            frm.add_custom_button(__("Start Work"), () => {
                frappe.confirm(__("Start work on this request?"), async () => {
                    await frm.set_value("status", "In Progress");
                    await frm.save();
                });
            });
        }

        if (frm.doc.status === "In Progress") {
            frm.add_custom_button(__("Resolve"), () => {
                frappe.prompt(
                    { fieldname: "note", fieldtype: "Small Text",
                      label: __("Resolution Note"), reqd: 1 },
                    async ({ note }) => {
                        const old = frm.doc.description || "";
                        await frm.set_value("description", `${old}\nResolution: ${note}`);
                        await frm.set_value("status", "Resolved");
                        await frm.save();
                    }
                );
            });
        }
    },

    toggle_fields(frm) {
        const rows = frm.doc.spare_parts || [];
        frm.toggle_display("spare_parts", !!frm.doc.item || rows.length > 0);
        frm.toggle_reqd("assigned_to", frm.doc.priority === "High");
        frm.toggle_enable("request_date", frm.is_new());
    },

    item(frm) {
        frm.trigger("toggle_fields");
    },

    priority(frm) {
        frm.trigger("toggle_fields");
        const days = { High: 1, Medium: 3, Low: 7 }[frm.doc.priority];
        if (days && frm.doc.request_date) {
            frm.set_value("sla_date",
                frappe.datetime.add_days(frm.doc.request_date, days));
        }
    },

    validate(frm) {
        if (frm.doc.sla_date && frm.doc.request_date
                && frm.doc.sla_date < frm.doc.request_date) {
            frappe.throw(__("SLA Date cannot be before Request Date"));
        }
    },

    before_save(frm) {
        frm.doc.description = (frm.doc.description || "").trim();
    },

    after_save(frm) {
        frappe.show_alert({ message: __("Request saved"), indicator: "green" });
    },

    before_submit(frm) {
        return new Promise((resolve, reject) => {
            frappe.confirm(__("Submit this request?"), resolve, reject);
        });
    },

    on_submit(frm) {
        frappe.show_alert({ message: __("Submitted"), indicator: "green" });
    },

    after_cancel(frm) {
        frappe.show_alert({ message: __("Cancelled"), indicator: "orange" });
    }
});

function set_amount(frm, cdt, cdn) {
    const row = locals[cdt][cdn];
    frappe.model.set_value(cdt, cdn, "amount", flt(row.qty) * flt(row.rate));
}

function show_total(frm) {
    const total = (frm.doc.spare_parts || []).reduce((s, r) => s + flt(r.amount), 0);
    frappe.show_alert(__("Spare parts total: {0}", [format_currency(total)]));
}

frappe.ui.form.on("Service Request Part", {
    async item(frm, cdt, cdn) {
        const row = locals[cdt][cdn];
        if (!row.item) return;
        const res = await frappe.xcall("frappe.client.get_value", {
            doctype: "Item",
            filters: { name: row.item },
            fieldname: "standard_rate"
        });
        await frappe.model.set_value(cdt, cdn, "rate", res.standard_rate || 0);
    },
    qty: set_amount,
    rate: set_amount,
    spare_parts_add(frm) {
        frappe.show_alert(__("Part row added"));
    },
    spare_parts_remove: show_total,
    form_render: show_total
});