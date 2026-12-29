# © 2026 Deltatech
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from collections import defaultdict

from odoo import api, fields, models

from .omfp_account_function import CLASS_8_9_ACTIVE_ACCOUNTS, get_omfp_usage


class AccountAccount(models.Model):
    _inherit = "account.account"

    l10n_ro_usage = fields.Selection(
        [("bifunctional", "Bifunctional"), ("activ", "Activ"), ("pasiv", "Pasiv")],
        string="Usage",
        default="bifunctional",
        help="Function of the account in the Romanian chart of accounts (OMFP 1802/2014): Activ (debit "
        "balance), Pasiv (credit balance) or Bifunctional (balance by its sign). Set from the synthetic "
        "account when the account is created; change it only for exceptions. Used by the trial balance "
        "and SAF-T (D406).",
    )

    @api.model
    def default_get(self, fields):
        defaults = super().default_get(fields)
        # A new record in the form must start empty: a default sent back by the web client would
        # hide that no usage was chosen, and create() could not take it from the account code.
        if "default_l10n_ro_usage" not in self.env.context:
            defaults.pop("l10n_ro_usage", None)
        return defaults

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("l10n_ro_usage"):
                code = vals.get("code")
                vals["l10n_ro_usage"] = get_omfp_usage(code) if code else "bifunctional"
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

    @api.model
    def _l10n_ro_set_class_8_9_usage(self):
        """Set Activ on the accounts of `CLASS_8_9_ACTIVE_ACCOUNTS` left on the former default, Bifunctional.

        A Bifunctional set by hand cannot be told apart from the default and is changed too.
        """
        domain = [("l10n_ro_usage", "=", "bifunctional")]
        for company in self.env["res.company"].sudo().search([("account_fiscal_country_id.code", "=", "RO")]):
            accounts = (
                self.sudo()
                .with_company(company)
                .with_context(active_test=False)
                .search([*domain, ("company_ids", "in", company.id)])
            )
            accounts.filtered(lambda account: (account.code or "").startswith(CLASS_8_9_ACTIVE_ACCOUNTS)).write(
                {"l10n_ro_usage": "activ"}
            )
