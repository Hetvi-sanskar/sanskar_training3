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

        // Task 17: quick add dialog and grid operation
        if (frm.doc.docstatus === 0) {
            frm.add_custom_button(__("Quick Add Parts"), () => open_quick_add(frm));

            const grid = frm.get_field("spare_parts").grid;
            grid.add_custom_button(__("Count Selected"), () => {
                frappe.msgprint(__("Selected rows: {0}", [grid.get_selected_children().length]));
            });
        }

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

function set_total(frm) {
    const total = (frm.doc.spare_parts || []).reduce((s, r) => s + flt(r.amount), 0);
    frm.set_value("total_amount", total);
}

function show_total(frm) {
    const total = (frm.doc.spare_parts || []).reduce((s, r) => s + flt(r.amount), 0);
    frappe.show_alert(__("Spare parts total: {0}", [format_currency(total)]));
}

function set_amount(frm, cdt, cdn) {
    const row = locals[cdt][cdn];
    frappe.model.set_value(cdt, cdn, "amount", flt(row.qty) * flt(row.rate))
        .then(() => set_total(frm));
}

async function get_rate(item) {
    const res = await frappe.xcall("frappe.client.get_value", {
        doctype: "Item",
        filters: { name: item },
        fieldname: "standard_rate"
    });
    return flt(res.standard_rate);
}

function open_quick_add(frm) {
    const d = new frappe.ui.Dialog({
        title: __("Quick Add Spare Parts"),
        size: "large",
        fields: [
            { fieldname: "replace", fieldtype: "Check", label: __("Replace existing rows") },
            {
                fieldname: "parts", fieldtype: "Table", label: __("Parts"),
                in_place_edit: true, data: [],
                fields: [
                    { fieldname: "item", fieldtype: "Link", options: "Item", label: __("Item"),
                      in_list_view: 1, reqd: 1,
                      get_query: () => ({ filters: { disabled: 0 } }) },
                    { fieldname: "qty", fieldtype: "Float", label: __("Qty"),
                      in_list_view: 1, default: 1 },
                    { fieldname: "rate", fieldtype: "Currency", label: __("Rate"),
                      in_list_view: 1 }
                ]
            }
        ],
        primary_action_label: __("Add"),
        async primary_action() {
            const values = d.get_values();
            if (!values) return;

            const parts = (values.parts || []).filter(p => p.item);
            if (!parts.length) {
                frappe.msgprint(__("Add at least one part"));
                return;
            }
            if (parts.some(p => flt(p.qty) <= 0)) {
                frappe.msgprint(__("Qty must be greater than 0"));
                return;
            }
            d.hide();

            for (const p of parts) {
                if (!flt(p.rate)) p.rate = await get_rate(p.item);
            }

            if (values.replace) frm.clear_table("spare_parts");

            parts.forEach(p => {
                frm.add_child("spare_parts", {
                    item: p.item,
                    qty: flt(p.qty),
                    rate: flt(p.rate),
                    amount: flt(p.qty) * flt(p.rate)
                });
            });

            frm.refresh_field("spare_parts");
            set_total(frm);
            frm.trigger("toggle_fields");
            frm.dirty();
            frappe.show_alert({ message: __("Parts added"), indicator: "green" });
        }
    });

    d.show();
    d.set_value("replace", 0);
}

frappe.ui.form.on("Service Request Part", {
    async item(frm, cdt, cdn) {
        const row = locals[cdt][cdn];
        if (!row.item) return;
        await frappe.model.set_value(cdt, cdn, "rate", await get_rate(row.item));
    },
    qty: set_amount,
    rate: set_amount,
    spare_parts_add(frm) {
        frappe.show_alert(__("Part row added"));
    },
    spare_parts_remove: set_total,
    form_render: show_total
});