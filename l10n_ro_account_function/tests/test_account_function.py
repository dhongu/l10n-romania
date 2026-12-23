# © 2026 Deltatech
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).
from odoo.tests import Form, tagged
from odoo.tests.common import TransactionCase

from ..models.omfp_account_function import get_omfp_function, get_omfp_usage


@tagged("post_install", "-at_install")
class TestAccountFunction(TransactionCase):
    def _account(self, code, **vals):
        return self.env["account.account"].create(
            {"name": f"Test {code}", "code": code, "account_type": "asset_current", **vals}
        )

    def test_omfp_function(self):
        cases = {
            "401100": "P",  # furnizori
            "411100": "A",  # clienți
            "442300": "P",  # 4423 TVA de plată
            "442820": "B",  # 4428 TVA neexigibilă
            "117500": "P",  # 1175 marcat (P)
            "518700": "A",  # 5187 dobânzi de încasat
            "518600": "P",  # 5186 dobânzi de plătit
            "281100": "P",  # amortizări
            "409100": "A",  # furnizori-debitori
            "609000": "P",
            "709000": "A",
            "801100": None,  # clasa 8
            "999001": None,
            "ABC": None,
        }
        for code, function in cases.items():
            with self.subTest(code=code):
                self.assertEqual(get_omfp_function(code), function)
        self.assertEqual(get_omfp_usage("801100"), "bifunctional")

    def test_create_sets_usage_from_code(self):
        self.assertEqual(self._account("401901").l10n_ro_usage, "pasiv")
        self.assertEqual(self._account("411901").l10n_ro_usage, "activ")
        self.assertEqual(self._account("473901").l10n_ro_usage, "bifunctional")
        self.assertEqual(self._account("801901").l10n_ro_usage, "bifunctional")

    def test_create_keeps_explicit_usage(self):
        self.assertEqual(self._account("401902", l10n_ro_usage="bifunctional").l10n_ro_usage, "bifunctional")

    def test_form_create_sets_usage_from_code(self):
        self.env.company.account_fiscal_country_id = self.env.ref("base.ro")
        form = Form(self.env["account.account"])
        self.assertFalse(form.l10n_ro_usage)
        form.name = "Test form"
        form.code = "401903"
        form.account_type = "liability_current"
        self.assertEqual(form.save().l10n_ro_usage, "pasiv")

    def test_form_create_keeps_chosen_usage(self):
        self.env.company.account_fiscal_country_id = self.env.ref("base.ro")
        form = Form(self.env["account.account"])
        form.name = "Test form"
        form.code = "401904"
        form.account_type = "liability_current"
        form.l10n_ro_usage = "bifunctional"
        self.assertEqual(form.save().l10n_ro_usage, "bifunctional")

    def test_init_usage_from_omfp(self):
        self.env.company.account_fiscal_country_id = self.env.ref("base.ro")
        account = self._account("281901")
        account.l10n_ro_usage = "activ"
        self.env["account.account"]._l10n_ro_init_usage_from_omfp()
        self.assertEqual(account.l10n_ro_usage, "pasiv")
