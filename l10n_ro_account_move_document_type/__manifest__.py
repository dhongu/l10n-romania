# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).
{
    "name": "Romania - Accounting Document Type",
    "version": "19.0.1.0.1",
    "author": "Terrabit, Dorin Hongu",
    "summary": "Supporting document type on journal entries: invoice, DVI, receipt, bank statement, journal entry",
    "development_status": "Mature",
    "website": "https://www.terrabit.ro",
    "category": "Localization",
    "depends": ["account", "l10n_ro"],
    "countries": ["ro"],
    "data": [
        "views/account_move_view.xml",
    ],
    "images": ["static/description/main_screenshot.png"],
    "pre_init_hook": "pre_init_hook",
    "license": "AGPL-3",
    "maintainers": ["dhongu"],
    "consultant_sheet": "full",
    "installable": True,
}
