# Copyright 2024 Terrabit
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

{
    "name": "Partner Data from OpenAPI",
    "summary": "Romania - Partner Create by VAT from OpenAPI",
    "version": "19.0.1.0.7",
    "author": "Terrabit, Dorin Hongu",
    "website": "https://www.terrabit.ro",
    "category": "Localization",
    "countries": ["ro"],
    "depends": [
        "base_vat",
        "l10n_ro_config",
        "l10n_ro_partner_create_by_vat",
        "l10n_ro_partner_create_by_vat_button",
    ],
    "installable": True,
    "images": ["static/description/main_screenshot.png"],
    "license": "AGPL-3",
    "consultant_sheet": "simple",
    "maintainers": ["dhongu", "VoicuStefan2001"],
    "application": False,
    "auto_install": False,
    "development_status": "Production/Stable",
}
