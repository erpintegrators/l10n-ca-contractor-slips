# Copyright 2026 Solvync Inc.
# License LGPL-3.0 (https://www.gnu.org/licenses/lgpl-3.0).
{
    "name": "T4A and T5018 Slips",
    "summary": (
        "Prepare T4A slips and T5018 slips in Odoo. Trace payments for Canadian contractor "
        "tax slips, including T4A box 048. Export CRA XML and recipient PDFs. "
        "See the setup guide at erpintegrators.com/odoo-t4a-t5018-slips/."
    ),
    "version": "19.0.1.7",
    "category": "Accounting/Localizations/Reporting",
    "author": "ERP Integrators (Solvync Inc.)",
    "website": "https://erpintegrators.com/odoo-t4a-t5018-slips/?utm_source=odoo_apps&utm_medium=referral&utm_campaign=l10n_ca_contractor_slips",
    "support": "info@erpintegrators.com",
    "license": "LGPL-3",
    "images": ["static/description/banner.png"],
    "countries": ["ca"],
    "depends": ["l10n_ca", "base_vat", "portal"],
    "data": [
        "security/ir.model.access.csv",
        "security/ir_rule.xml",
        "data/account_account_tag_data.xml",
        "data/ir_sequence_data.xml",
        "data/ir_cron_data.xml",
        "report/l10n_ca_slip_templates.xml",
        "report/l10n_ca_slip_reports.xml",
        "data/mail_template_data.xml",
        "views/res_config_settings_views.xml",
        "views/res_partner_views.xml",
        "views/account_move_views.xml",
        "views/l10n_ca_slip_views.xml",
        "views/l10n_ca_slip_return_views.xml",
        "views/l10n_ca_slip_menus.xml",
        "views/portal_templates.xml",
    ],
    "development_status": "Production/Stable",
    "price": 199.0,
    "currency": "USD",
    "post_init_hook": "post_init_hook",
    "uninstall_hook": "uninstall_hook",
}
