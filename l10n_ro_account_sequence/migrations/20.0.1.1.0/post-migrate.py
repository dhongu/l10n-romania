# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).
"""Tipul documentului pe notele plăților prin casă înregistrate înainte de acest modul de tipuri.

Se schimbă doar notele care au încă tipul implicit: pe o bază venită de pe 19.0.1.1.0 sau cu
`l10n_ro_account_move_document_type` deja instalat, tipul ales de contabil se păstrează.
"""

from odoo.tools import SQL


def migrate(cr, version):
    cr.execute(
        SQL(
            """
            UPDATE account_move am
               SET l10n_ro_document_type = am.l10n_ro_cash_document_type
              FROM account_journal journal
             WHERE journal.id = am.journal_id
               AND journal.type = 'cash'
               AND am.move_type = 'entry'
               AND am.l10n_ro_cash_document_type IN %s
               AND (am.l10n_ro_document_type IS NULL OR am.l10n_ro_document_type IN %s)
            """,
            ("customer_receipt", "supplier_receipt", "payment_disposal", "cash_collection"),
            ("cash_document", "journal_entry"),
        )
    )
