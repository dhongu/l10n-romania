# © 2026 Terrabit
# See README.rst file on addons root folder for license details
#
# Capturi de ecran pentru fișa „Funcțiunea conturilor (activ / pasiv / bifuncțional)" — generate
# în timpul testelor, în limba RO, pe planul de conturi RO.
#
# Seed: compania RO cu planul de conturi din `l10n_ro`; un cont analitic nou de furnizori (401.01),
# creat fără funcțiune, primește funcțiunea din OMFP; contul 581 (Viramente interne) primește
# manual altă funcțiune (excepția pe cont).
#
# Rulare:
#   ./odoo/odoo-bin -c odoo.conf -d <db> -i deltatech_doc_screenshots -u l10n_ro_account_function \
#       --test-tags=/l10n_ro_account_function:TestAccountFunctionScreenshots --stop-after-init
import json
import unittest

from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon

try:
    from odoo.addons.deltatech_doc_screenshots.tests.screenshot_case import ScreenshotCase
except ImportError:
    ScreenshotCase = None

# conturile din lista plan de conturi: câte un exemplu pentru fiecare regulă a tabelei OMFP
SAMPLE_CODES = ["101", "1175", "2813", "4091", "4111", "401", "4423", "4428", "5121", "5187", "607", "707"]


@tagged("-at_install", "post_install", "fise_screenshots")
class TestAccountFunctionScreenshots(AccountTestInvoicingCommon, ScreenshotCase or object):
    screenshots_module = "l10n_ro_account_function"

    @classmethod
    @AccountTestInvoicingCommon.setup_country("ro")
    def setUpClass(cls):
        if ScreenshotCase is None:
            raise unittest.SkipTest("deltatech_doc_screenshots indisponibil")
        super().setUpClass()
        cls.prepare_ro_company(name="RO Company")
        env = cls.env
        company = env.company
        env.ref("base.user_admin").write({"company_ids": [(4, company.id)], "company_id": company.id})

        Account = env["account.account"].with_company(company)

        def account(code):
            return Account.search(
                [("code", "=like", f"{code}%"), ("company_ids", "in", company.id)], order="code", limit=1
            )

        cls.sample_accounts = Account.browse()
        for code in SAMPLE_CODES:
            cls.sample_accounts |= account(code)
        cls.depreciation = account("2813")

        # cont analitic nou: funcțiunea vine din contul sintetic 401 (Pasiv)
        cls.new_account = Account.create(
            {"code": "401001", "name": "Furnizori servicii IT", "account_type": "liability_payable", "reconcile": True}
        )
        # excepție pe cont: 581 e (A/P) în planul de conturi, dar Capitolul 16 îl numește „cont de activ"
        cls.exception_account = account("581")
        cls.exception_account.l10n_ro_usage = "activ"
        cls.sample_accounts |= cls.new_account | cls.exception_account

        cls.act_accounts = env.ref("account.action_account_form").id

    def _accounts_list_eval(self, domain, group_by=None):
        context = {"group_by": group_by} if group_by else {}
        return (
            "async () => { const sleep = (ms) => new Promise((r) => setTimeout(r, ms));"
            "await odoo.__WOWL_DEBUG__.root.env.services.action.doAction({"
            "type: 'ir.actions.act_window', res_model: 'account.account', "
            f"domain: {json.dumps(domain)}, views: [[false, 'list'], [false, 'form']], "
            f"context: {json.dumps(context)}, name: 'Plan de Conturi'}}, {{clearBreadcrumbs: true}});"
            "await sleep(1500);"
            # coloana Funcțiune e opțională (ascunsă implicit): o afișăm din meniul coloanelor
            "const toggler = document.querySelector('.o_optional_columns_dropdown_toggle');"
            "if (toggler) { toggler.click(); await sleep(500);"
            " for (const item of document.querySelectorAll('.o-dropdown--menu .dropdown-item')) {"
            "  if (item.textContent.trim() === 'Funcțiune') {"
            "   const input = item.querySelector('input'); if (input && !input.checked) { input.click(); } } }"
            " await sleep(500); document.body.click(); await sleep(500); }"
            "for (const row of document.querySelectorAll('.o_group_header')) { row.click(); await sleep(400); } }"
        )

    def test_capture_fise(self):
        form = "model=account.account&view_type=form"
        self.capture_screenshots(
            [
                # 1. Planul de conturi cu coloana Funcțiune: câte un exemplu pentru fiecare regulă
                {
                    "url": f"action={self.act_accounts}",
                    "name": "01_plan_conturi_functiune.png",
                    "wait": ".o_list_view",
                    "eval": self._accounts_list_eval([("id", "in", self.sample_accounts.ids)]),
                    "eval_wait": 4000,
                    "highlight": ["th[data-name='l10n_ro_usage']"],
                    "full": True,
                    "settle": 2000,
                },
                # 2. Formularul unui cont rectificativ: tip Odoo de activ, funcțiune Pasiv
                {
                    "url": f"action={self.act_accounts}&id={self.depreciation.id}&{form}",
                    "name": "02_cont_amortizare_pasiv.png",
                    "wait": ".o_form_view",
                    "highlight": ["div[name='account_type']", "div[name='l10n_ro_usage']"],
                    "settle": 2000,
                },
                # 3. Cont analitic nou: funcțiunea completată din contul sintetic 401
                {
                    "url": f"action={self.act_accounts}&id={self.new_account.id}&{form}",
                    "name": "03_cont_nou_functiune.png",
                    "wait": ".o_form_view",
                    "highlight": ["div[name='code']", "div[name='l10n_ro_usage']"],
                    "settle": 2000,
                },
                # 4. Excepția pe cont: 581 trecut manual pe Activ
                {
                    "url": f"action={self.act_accounts}&id={self.exception_account.id}&{form}",
                    "name": "04_exceptie_581_activ.png",
                    "wait": ".o_form_view",
                    "highlight": ["div[name='code']", "div[name='l10n_ro_usage']"],
                    "settle": 2000,
                },
                # 5. Conturile grupate după funcțiune, pentru verificarea finală
                {
                    "url": f"action={self.act_accounts}",
                    "name": "05_conturi_grupate_functiune.png",
                    "wait": ".o_list_view",
                    "eval": self._accounts_list_eval(
                        [("id", "in", self.sample_accounts.ids)], group_by=["l10n_ro_usage"]
                    ),
                    "eval_wait": 5000,
                    "full": True,
                    "settle": 2000,
                },
            ],
            hide_systray=True,
        )
