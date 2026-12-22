# ©  2025 Deltatech
#              Dorin Hongu <dhongu(@)gmail(.)com
# See README.rst file on addons root folder for license details

{
    "name": "Romania - Storno Enhancements",
    "summary": "Romania - Storno Enhancements",
    "version": "19.0.1.1.0",
    "author": "Dorin Hongu, Terrabit",
    "website": "https://www.terrabit.ro",
    "category": "Localization",
    "depends": ["account", "l10n_ro", "l10n_ro_account_function"],
    "countries": ["ro"],
    "data": ["views/account_move_view.xml"],
    "images": ["static/description/main_screenshot.png"],
    "license": "AGPL-3",
    "maintainers": ["dhongu"],
    "development_status": "Production/Stable",
    "pre_init_hook": "pre_init_hook",
    "consultant_sheet": "full",
}
