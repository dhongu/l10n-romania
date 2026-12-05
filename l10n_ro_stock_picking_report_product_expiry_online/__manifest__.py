# ©  2026 Terrabit
# See README.rst file on addons root folder for license details
{
    "name": "Romania - Picking Reports - Product Expiry for Odoo Online",
    "summary": "Expiration date of the lot on the Romanian delivery note, on Odoo Online too (no Python)",
    "images": ["static/description/main_screenshot.png"],
    "license": "AGPL-3",
    "maintainers": ["dhongu"],
    "consultant_sheet": "full",
    "version": "19.0.1.0.0",
    "development_status": "Beta",
    "author": "Terrabit, Dorin Hongu",
    "website": "https://www.terrabit.ro",
    "category": "Localization",
    "countries": ["ro"],
    "depends": ["l10n_ro_picking_report_online", "product_expiry"],
    # the classic module adds the same column to the classic delivery note
    "excludes": ["l10n_ro_stock_picking_report_product_expiry"],
    "data": [
        "views/report_picking.xml",
    ],
    "auto_install": True,
}
