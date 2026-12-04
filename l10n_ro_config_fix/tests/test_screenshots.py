# Copyright 2026 Terrabit
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html)
#
# Capturi de ecran pentru fișa „Setările românești vizibile după țara fiscală".
#
# Modulul nu are ecran propriu: efectul lui se vede în aplicația „România" din Setări. Compania
# are țara fiscală România, dar planul de conturi rămâne cel generic, scenariul pentru care există
# modulul. Prima captură arată starea fără modul: verificarea OCA (`chart_template == "ro"`) e
# pusă înapoi pe durata ei, prin `patch.object`, pentru că modulul se instalează automat odată cu
# `l10n_ro_config`. A doua captură e starea cu modulul instalat.
#
# Rulare — RESTRÂNSĂ LA CLASĂ, altfel se rescriu capturile tuturor modulelor cu test de fișe:
#   ./odoo/odoo-bin -c odoo.conf -d <db> -i l10n_ro_config_fix,l10n_ro_doc_screenshots \
#       --test-tags=/l10n_ro_config_fix:TestConfigFixScreenshots --stop-after-init
import unittest
from unittest.mock import patch

from odoo.http import request
from odoo.tests import tagged

from ..models.res_company import ResCompany

try:
    from odoo.addons.l10n_ro_doc_screenshots.tests.screenshot_case import ScreenshotCase
except ImportError:
    ScreenshotCase = None

APP = ".settings_tab [data-key='l10n_ro_config']"
ACCOUNTING = "#l10n_ro_accounting"
CONFIG = "#l10n_ro_config"
# aplicația România de la titlul ei: cu și fără modul, același cadru
# țara fiscală, în blocul Taxe al aplicației Facturare: dovada din GIF
FISCAL_COUNTRY = "#tax_fiscal_country_234"
FISCAL_COUNTRY_SCROLL = f"document.querySelector('{FISCAL_COUNTRY}').scrollIntoView({{block: 'center'}})"
SCROLL_TOP = "document.querySelector('.app_settings_block[data-key=\"l10n_ro_config\"]').scrollIntoView()"


def _oca_check(self, company=False):
    """Verificarea din l10n_ro_config, fără modul: doar planul de conturi „ro" contează"""
    record = self.browse(company) if company else self
    return record.l10n_ro_accounting


# GIF-ul arată ambele stări în aceeași sesiune: cât timp browserul are cookie-ul, serverul
# răspunde ca fără modul
BEFORE_COOKIE = "fise_fara_modul"
_fix_check = ResCompany._check_is_l10n_ro_record
# clientul web ține vederile în IndexedDB și afișează întâi copia veche: o golim la comutare
CLEAR_VIEW_CACHE = "indexedDB.databases().then((dbs) => dbs.forEach((db) => indexedDB.deleteDatabase(db.name)))"


def _gif_check(self, company=False):
    if request and request.httprequest.cookies.get(BEFORE_COOKIE):
        return _oca_check(self, company=company)
    return _fix_check(self, company=company)


@tagged("-at_install", "post_install", "fise_screenshots")
class TestConfigFixScreenshots(ScreenshotCase or object):
    screenshots_module = "l10n_ro_config_fix"

    @classmethod
    def setUpClass(cls):
        if ScreenshotCase is None:
            raise unittest.SkipTest("l10n_ro_doc_screenshots indisponibil")
        super().setUpClass()
        env = cls.env
        company = cls.prepare_ro_company(name="RO Company")
        env.ref("base.user_admin").group_ids |= env.ref("l10n_ro_config.group_ro_menus")
        # țara fiscală România, dar planul de conturi generic: scenariul pentru care există modulul
        company.write(
            {
                "account_fiscal_country_id": env.ref("base.ro").id,
                "chart_template": "generic_coa",
                "l10n_ro_share_capital": 200,
                "l10n_ro_caen_code": "6201",
                # taxele implicite rămase de la planul generic (15% US) nu țin de exemplu
                "account_sale_tax_id": False,
                "account_purchase_tax_id": False,
            }
        )
        env.flush_all()
        assert not company.l10n_ro_accounting, "planul de conturi trebuie să fie altul decât „ro”"
        cls.settings = env.ref("account.action_account_config").id

    def _shots(self):
        return [
            {
                "url": f"action={self.settings}",
                "name": "01_setari_ascunse_fara_modul.png",
                "wait": ".o_setting_box",
                "timeout": 60000,
                "click_btn": APP,
                "wait_after": ".app_settings_block[data-key='l10n_ro_config']",
                "eval": SCROLL_TOP,
                "settle": 2000,
            },
            {
                "url": f"action={self.settings}",
                "name": "02_setari_vizibile_cu_modul.png",
                "wait": ".o_setting_box",
                "timeout": 60000,
                "click_btn": APP,
                "wait_after": ACCOUNTING,
                "eval": SCROLL_TOP,
                "highlight": [ACCOUNTING, CONFIG],
                "settle": 2000,
            },
        ]

    def _capture(self, lang="ro_RO"):
        before, after = self._shots()
        with patch.object(ResCompany, "_check_is_l10n_ro_record", _oca_check):
            self.capture_screenshots([before], lang=lang)
        self.capture_screenshots([after], lang=lang)

    def test_capture_fise(self):
        self._capture()

    def test_capture_usage(self):
        self._capture(lang="en_US")

    def test_capture_gif(self):
        settings = f"action={self.settings}"
        with patch.object(ResCompany, "_check_is_l10n_ro_record", _gif_check):
            self._record_gif(settings)

    def _record_gif(self, settings):
        self.capture_gif(
            [
                {
                    "goto": settings,
                    "wait": ".o_setting_box",
                    "timeout": 60000,
                    "eval": f"document.cookie = '{BEFORE_COOKIE}=1; path=/'; {CLEAR_VIEW_CACHE}",
                },
                {
                    "path": "/odoo/action-account.action_account_config",
                    "wait": ".o_setting_box",
                    "timeout": 60000,
                    "eval": FISCAL_COUNTRY_SCROLL,
                    "caption": "Romania is the fiscal country, but the chart is not the Romanian one",
                    "move": FISCAL_COUNTRY,
                },
                {"click": APP, "wait_after": ".app_settings_block[data-key='l10n_ro_config']"},
                {"eval": SCROLL_TOP, "caption": "Without the fix, every Romanian setting is hidden", "hold": 2500},
                {"caption": "", "hold": 300},
                {
                    "goto": settings,
                    "wait": ".o_setting_box",
                    "timeout": 60000,
                    "eval": f"document.cookie = '{BEFORE_COOKIE}=; path=/; max-age=0'; {CLEAR_VIEW_CACHE}",
                },
                {
                    "path": "/odoo/action-account.action_account_config",
                    "wait": ".o_setting_box",
                    "timeout": 60000,
                    "eval": FISCAL_COUNTRY_SCROLL,
                    "caption": "With the fix, the fiscal country is enough",
                    "move": FISCAL_COUNTRY,
                },
                {"click": APP, "wait_after": ACCOUNTING},
                {
                    "eval": SCROLL_TOP,
                    "caption": "The Romanian settings are back in place",
                    "move": CONFIG,
                    "hold": 3000,
                },
                {"caption": "", "hide_cursor": True, "hold": 600},
            ],
            lang="en_US",
        )
