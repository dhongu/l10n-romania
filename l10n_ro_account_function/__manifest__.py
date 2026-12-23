# © 2026 Deltatech
#              Dorin Hongu <dhongu(@)gmail(.)com
# See README.rst file on addons root folder for license details

{
    "name": "Romania - Account Function",
    "summary": "Account function (asset, liability, bifunctional) from OMFP 1802/2014",
    "version": "20.0.1.0.1",
    "author": "Dorin Hongu, Terrabit",
    "website": "https://www.terrabit.ro",
    "category": "Localization",
    "depends": ["account", "l10n_ro"],
    "countries": ["ro"],
    "data": ["views/account_account_views.xml"],
    "images": ["static/description/main_screenshot.png"],
    "license": "LGPL-3",
    "maintainers": ["dhongu"],
    "development_status": "Production/Stable",
    "consultant_sheet": "full",
    "pre_init_hook": "pre_init_hook",
    "post_init_hook": "post_init_hook",
}
