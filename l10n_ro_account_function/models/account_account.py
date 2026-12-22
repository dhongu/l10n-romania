# © 2026 Deltatech
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from collections import defaultdict

from odoo import api, fields, models

from .omfp_account_function import get_omfp_usage


class AccountAccount(models.Model):
    _inherit = "account.account"

    l10n_ro_usage = fields.Selection(
        [("bifunctional", "Bifunctional"), ("activ", "Activ"), ("pasiv", "Pasiv")],
        string="Usage",
        default="bifunctional",
        help="Function of the account in the Romanian chart of accounts (OMFP 1802/2014): Activ (debit "
        "balance), Pasiv (credit balance) or Bifunctional (balance by its sign). Set from the synthetic "
        "account when the account is created; change it only for exceptions. Used by storno, the trial "
        "balance and SAF-T (D406).",
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if "l10n_ro_usage" not in vals and vals.get("code"):
                vals["l10n_ro_usage"] = get_omfp_usage(vals["code"])
        return super().create(vals_list)

    @api.model
    def _l10n_ro_init_usage_from_omfp(self):
        """Set `l10n_ro_usage` from OMFP on the accounts of the Romanian companies, by the account code."""
        for company in self.env["res.company"].sudo().search([("account_fiscal_country_id.code", "=", "RO")]):
            accounts = (
                self.sudo()
                .with_company(company)
                .with_context(active_test=False)
                .search([("company_ids", "in", company.id)])
            )
            by_usage = defaultdict(lambda: self.browse())
            for account in accounts:
                by_usage[get_omfp_usage(account.code)] |= account
            for usage, usage_accounts in by_usage.items():
                usage_accounts.write({"l10n_ro_usage": usage})
