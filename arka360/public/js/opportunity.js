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