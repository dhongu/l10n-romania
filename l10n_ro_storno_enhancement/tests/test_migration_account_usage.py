# © 2026 Terrabit - Dorin Hongu
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).
import importlib.util
from pathlib import Path

from odoo.tests import tagged
from odoo.tests.common import TransactionCase

MIGRATION = Path(__file__).parent.parent / "migrations" / "20.0.1.1.0" / "post-migrate.py"


def _load_migration():
    spec = importlib.util.spec_from_file_location("l10n_ro_storno_enhancement_post_migrate_20_0_1_1_0", MIGRATION)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@tagged("post_install", "-at_install")
class TestMigrationAccountUsage(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.migration = _load_migration()
        cls.company = cls.env.company
        cls.company.account_fiscal_country_id = cls.env.ref("base.ro")

    def _account(self, code, usage, company=None):
        company = company or self.company
        return (
            self.env["account.account"]
            .with_company(company)
            .create(
                {
                    "name": f"TEST {code}",
                    "code": code,
                    "account_type": "asset_current",
                    "company_ids": [company.id],
                    "l10n_ro_usage": usage,
                }
            )
        )

    def test_fix_account_usage(self):
        tva_de_plata = self._account("442399", "activ")  # 4423 left activ by the former lists
        dobanzi = self._account("518799", "pasiv")  # 5187 left pasiv by the former lists
        default_467 = self._account("467199", "bifunctional")  # default, OMFP gives pasiv
        manual_281 = self._account("281199", "activ")  # set by hand: kept
        default_473 = self._account("473199", "bifunctional")  # bifunctional in OMFP: kept

        self.migration.fix_account_usage(self.env)

        self.assertEqual(tva_de_plata.l10n_ro_usage, "pasiv")
        self.assertEqual(dobanzi.l10n_ro_usage, "activ")
        self.assertEqual(default_467.l10n_ro_usage, "pasiv")
        self.assertEqual(manual_281.l10n_ro_usage, "activ")
        self.assertEqual(default_473.l10n_ro_usage, "bifunctional")

    def test_migrate_skips_databases_fixed_on_19(self):
        account = self._account("467199", "bifunctional")  # set by hand after the 19.0.1.1.0 script
        self.env.flush_all()

        self.migration.migrate(self.env.cr, "19.0.1.1.0")
        self.assertEqual(account.l10n_ro_usage, "bifunctional")

        self.migration.migrate(self.env.cr, "20.0.1.0.2")
        account.invalidate_recordset()
        self.assertEqual(account.l10n_ro_usage, "pasiv")

    def test_fix_account_usage_only_romanian_companies(self):
        company_fr = self.env["res.company"].create({"name": "TEST FR", "country_id": self.env.ref("base.fr").id})
        company_fr.account_fiscal_country_id = self.env.ref("base.fr")
        account_fr = self._account("467199", "bifunctional", company=company_fr)

        self.migration.fix_account_usage(self.env)

        self.assertEqual(account_fr.l10n_ro_usage, "bifunctional")
