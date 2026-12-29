# © 2026 Deltatech
# See README.rst file on addons root folder for license details

from odoo.tools.sql import column_exists

KEEP_PARAM = "l10n_ro_account_function.keep_usage"


def pre_init_hook(env):
    """The field was defined before by `l10n_ro_storno_enhancement`: keep the values already set."""
    if column_exists(env.cr, "account_account", "l10n_ro_usage"):
        env["ir.config_parameter"].sudo().set_param(KEEP_PARAM, "1")


def post_init_hook(env):
    params = env["ir.config_parameter"].sudo()
    if params.get_param(KEEP_PARAM):
        params.search([("key", "=", KEEP_PARAM)]).unlink()
        env["account.account"]._l10n_ro_set_class_8_9_usage()
        return
    env["account.account"]._l10n_ro_init_usage_from_omfp()
