# © 2026 Deltatech
# See README.rst file on addons root folder for license details
"""The account usage moved to l10n_ro_account_function, filled from OMFP 1802/2014.

The former code lists of this module left some accounts on a wrong function. Fix only the values
the lists set (or the default), on the companies with Romania as fiscal country, so a value changed by
hand is kept:
- default `bifunctional` where OMFP gives activ or pasiv (e.g. 1175, 467, 490, 616-618, 694, 697, 794);
- 4423 (TVA de plată) set as activ, 5187 (dobânzi de încasat) set as pasiv.
"""

import logging

from odoo import SUPERUSER_ID, api
from odoo.tools import parse_version

from odoo.addons.l10n_ro_account_function.models.omfp_account_function import get_omfp_function, get_omfp_usage

_logger = logging.getLogger(__name__)

WRONG_USAGE = {"4423": "activ", "5187": "pasiv"}


def is_already_fixed(version):
    """The 19.0.1.1.0 script of this module already ran: do not overwrite what was set by hand since."""
    return parse_version("19.0.1.1.0") <= parse_version(version) < parse_version("20.0")


def migrate(cr, version):
    if is_already_fixed(version):
        return
    env = api.Environment(cr, SUPERUSER_ID, {})
    fix_account_usage(env)


def fix_account_usage(env):
    """Fix the usage on the accounts of the Romanian companies (as l10n_ro_account_function fills it)."""
    for company in env["res.company"].search([("account_fiscal_country_id.code", "=", "RO")]):
        accounts = (
            env["account.account"]
            .with_company(company)
            .with_context(active_test=False)
            .search([("company_ids", "in", company.id)])
        )
        for account in accounts:
            code = account.code or ""
            usage = account.l10n_ro_usage
            wrong = usage == "bifunctional" and get_omfp_function(code) in ("A", "P")
            wrong = wrong or WRONG_USAGE.get(code[:4]) == usage
            if wrong:
                new_usage = get_omfp_usage(code)
                _logger.info("Account %s: usage %s -> %s (OMFP)", code, usage, new_usage)
                account.l10n_ro_usage = new_usage
