# © 2026 Deltatech
# See README.rst file on addons root folder for license details
"""Activ, not Bifunctional, on 891, 892, 903, 921-925, 931, 933 and their analytic accounts.

The folder has no Odoo series on purpose: a database already on 19.0.1.1.0 does not run it again, so
a Bifunctional set by hand after that version is kept.
"""

from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    env = api.Environment(cr, SUPERUSER_ID, {})
    env["account.account"]._l10n_ro_set_class_8_9_usage()
