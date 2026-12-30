frappe.ui.form.on('Opportunity', {
    custom_update_lead: function(frm) {
        frappe.call({
            method: 'arka360.arka360.api.arka360_integration.create_lead_in_arka360_for_opportunity',
            args: {
                opportunity: frm.doc.name
            },
            callback: function(r) {
                if (r.message) {
                    frappe.msgprint('Lead created successfully in Arka360');
                    frm.refresh();
                }
            },
            error: function(r) {
                frappe.msgprint('Error creating lead in Arka360');
            }
        });
    }
});

frappe.ui.form.on('Opprtunity Quote', {
    custom_quotes_add: function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];

        // A duplicated row arrives with its fields already copied in
        // (e.g. design_name); a genuinely blank new row does not.
        if (!row.design_name) {
            return;
        }

        // The grid opens the new row's edit panel right after this handler
        // runs; close it back to the grid list so it's clear a duplicate was
        // made instead of leaving what looks like the source row's data open.
        setTimeout(() => {
            let grid_row = frm.fields_dict.custom_quotes.grid.grid_rows_by_docname[cdn];
            grid_row && grid_row.toggle_view(false);
        }, 0);

        let source_row = (frm.doc.custom_quotes || []).find(
            r => r.name !== row.name && r.idx === row.idx - 1
        );

        frappe.model.set_value(cdt, cdn, 'is_duplicated', 1);
        frappe.model.set_value(cdt, cdn, 'original_name', source_row ? source_row.name : '');

        // These shouldn't carry over from the source row on duplication.
        frappe.model.set_value(cdt, cdn, 'design_link', '');
        frappe.model.set_value(cdt, cdn, 'arka360_synced', 0);
        frappe.model.set_value(cdt, cdn, 'no_of_panels', '');
        frappe.model.set_value(cdt, cdn, 'no_of_inverters', '');
        frappe.model.set_value(cdt, cdn, 'custom_monthly', '');
        frappe.model.set_value(cdt, cdn, 'custom_ppw_rate', '');
        frappe.model.set_value(cdt, cdn, 'custom_kwh_rate', '');
        frappe.model.set_value(cdt, cdn, 'financer_name', '');
        frappe.model.set_value(cdt, cdn, 'financer_link', '');
    }
});