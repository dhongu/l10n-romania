# ©  2026 Terrabit
# See README.rst file on addons root folder for license details
{
    "name": "Romania - Batch Delivery Note for Odoo Online",
    "summary": "The Romanian delivery note of a batch transfer, on Odoo Online too (no Python)",
    "images": ["static/description/main_screenshot.png"],
    "license": "AGPL-3",
    "maintainers": ["dhongu"],
    "consultant_sheet": "full",
    "version": "19.0.1.0.0",
    "development_status": "Beta",
    "author": "Dan Stoica, Terrabit",
    "website": "https://www.terrabit.ro",
    "category": "Localization",
    "countries": ["ro"],
    "depends": [
        "l10n_ro_picking_report_online",
        "stock_picking_batch",
    ],
    # the classic module prints the same delivery note from the classic reports
    "excludes": ["l10n_ro_stock_picking_batch_report", "l10n_ro_stock_picking_comment_template"],
    "data": [
        "views/l10n_ro_batch_report.xml",
    ],
}
