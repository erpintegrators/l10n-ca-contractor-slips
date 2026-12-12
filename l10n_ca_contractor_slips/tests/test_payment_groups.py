# Copyright 2026 Solvync Inc.
# License LGPL-3.0 (https://www.gnu.org/licenses/lgpl-3.0).
from contextlib import contextmanager
from unittest.mock import patch

from odoo.exceptions import UserError
from odoo.tests import tagged

from .common import L10nCaSlipsCommon


@tagged("post_install", "-at_install")
class TestPaymentGroups(L10nCaSlipsCommon):

    @contextmanager
    def _without_entries(self):
        with patch.object(type(self.env["account.move"]), "_get_invoice_in_payment_state", lambda self: "in_payment"):
            yield

    def _group(self, docs, amount=None, currency=None, date="2026-03-15"):
        values = {"payment_date": date, "journal_id": self.moveless_journal.id, "group_payment": True}
        if amount is not None:
            values["amount"] = amount
        if currency:
            values["currency_id"] = currency.id
        wizard = self.env["account.payment.register"].with_context(
            active_model="account.move", active_ids=docs.ids,
        ).create(values)
        payment = wizard._create_payments()
        self.assertEqual(len(payment), 1)
        self.assertFalse(payment.move_id)
        return payment

    def test_service_bill_goods_credit_keeps_service_amount(self):
        with self._without_entries():
            bill = self._fee_bill(self.contractor_a, "2026-03-01", 1000)
            credit = self._bill(self.contractor_a, "2026-03-02", [(200, self.goods_product, None)], move_type="in_refund")
            self._group(bill | credit)
            self.assertAlmostEqual(self._return().slip_ids.amount_reported, 1000)

    def test_goods_bill_service_credit_reduces_service_amount(self):
        with self._without_entries():
            self._pay(self._fee_bill(self.contractor_a, "2026-02-01", 2000), "2026-02-15")
            bill = self._bill(self.contractor_a, "2026-03-01", [(1000, self.goods_product, None)])
            credit = self._fee_bill(self.contractor_a, "2026-03-02", 200, move_type="in_refund")
            self._group(bill | credit)
            self.assertAlmostEqual(self._return().slip_ids.amount_reported, 1800)

    def test_net_refund_uses_each_documents_direction(self):
        with self._without_entries():
            self._pay(self._fee_bill(self.contractor_a, "2026-02-01", 2000), "2026-02-15")
            bill = self._bill(self.contractor_a, "2026-03-01", [(200, self.goods_product, None)])
            credit = self._fee_bill(self.contractor_a, "2026-03-02", 1000, move_type="in_refund")
            payment = self._group(bill | credit)
            self.assertEqual(payment.payment_type, "inbound")
            self.assertAlmostEqual(self._return().slip_ids.amount_reported, 1000)

    def test_grouped_service_credit_with_tax(self):
        with self._without_entries():
            bill = self._fee_bill(self.contractor_a, "2026-03-01", 1000, taxes=self.gst)
            credit = self._fee_bill(self.contractor_a, "2026-03-02", 200, taxes=self.gst, move_type="in_refund")
            self._group(bill | credit)
            slip = self._return().slip_ids
            self.assertAlmostEqual(slip.amount_reported, 800)
            self.assertAlmostEqual(slip.amount_incl, 840)

    def test_multiple_bills_and_credit_keep_each_service_share(self):
        with self._without_entries():
            first = self._fee_bill(self.contractor_a, "2026-03-01", 1000)
            second = self._bill(self.contractor_a, "2026-03-02", [(800, self.fees_account, None), (400, self.goods_product, None)])
            credit = self._bill(self.contractor_a, "2026-03-03", [(200, self.goods_product, None)], move_type="in_refund")
            self._group(first | second | credit)
            self.assertAlmostEqual(self._return().slip_ids.amount_reported, 1800)

    def test_foreign_currency_uses_payment_rate_for_signed_documents(self):
        with self._without_entries():
            usd = self.setup_other_currency("USD", rates=[("2026-01-01", .8), ("2026-06-01", .625)])
            bill = self._bill(self.contractor_a, "2026-03-01", [(1000, self.fees_account, None)], currency=usd)
            credit = self._bill(self.contractor_a, "2026-03-02", [(200, self.goods_product, None)], move_type="in_refund", currency=usd)
            self._group(bill | credit, currency=usd, date="2026-06-15")
            self.assertAlmostEqual(self._return().slip_ids.amount_reported, 1600)

    def test_partial_group_requires_reconciled_allocation(self):
        with self._without_entries():
            bill = self._fee_bill(self.contractor_a, "2026-03-01", 1000)
            credit = self._bill(self.contractor_a, "2026-03-02", [(200, self.goods_product, None)], move_type="in_refund")
            self._group(bill | credit, amount=400)
            with self.assertRaisesRegex(UserError, "journal entry"):
                self._return()

    def test_different_payment_currency_requires_reconciled_allocation(self):
        with self._without_entries():
            usd = self.setup_other_currency("USD", rates=[("2026-01-01", .8)])
            bill = self._bill(self.contractor_a, "2026-03-01", [(1000, self.fees_account, None)], currency=usd)
            credit = self._bill(self.contractor_a, "2026-03-02", [(200, self.goods_product, None)], move_type="in_refund", currency=usd)
            self._group(bill | credit, currency=self.cad)
            with self.assertRaisesRegex(UserError, "journal entry"):
                self._return()

    def test_goods_only_group_does_not_block_unrelated_service_return(self):
        with self._without_entries():
            bill = self._bill(self.contractor_a, "2026-03-01", [(1000, self.goods_product, None)])
            credit = self._bill(self.contractor_a, "2026-03-02", [(200, self.goods_product, None)], move_type="in_refund")
            self._group(bill | credit, amount=400)
            self.assertFalse(self._return().slip_ids)

    def test_t5018_services_threshold_uses_signed_service_values(self):
        with self._without_entries():
            bill = self._bill(self.sub_corp, "2026-03-01", [(1000, self.construction_account, self.gst)])
            credit = self._bill(self.sub_corp, "2026-03-02", [(200, self.goods_product, self.gst)], move_type="in_refund")
            self._group(bill | credit)
            slip = self._return("t5018").slip_ids
            self.assertAlmostEqual(slip.amount_reported, 1050)

    def test_t5018_goods_credit_against_whole_mixed_bill(self):
        with self._without_entries():
            bill = self._bill(self.sub_corp, "2026-03-01", [(1000, self.construction_account, None), (800, self.goods_product, None)])
            credit = self._bill(self.sub_corp, "2026-03-02", [(200, self.goods_product, None)], move_type="in_refund")
            self._group(bill | credit)
            self.assertAlmostEqual(self._return("t5018").slip_ids.amount_reported, 1600)

    def test_t5018_services_only_setting_keeps_service_amount(self):
        self.company.l10n_ca_t5018_include_mixed_goods = False
        with self._without_entries():
            bill = self._bill(self.sub_corp, "2026-03-01", [(1000, self.construction_account, None), (800, self.goods_product, None)])
            credit = self._bill(self.sub_corp, "2026-03-02", [(200, self.goods_product, None)], move_type="in_refund")
            self._group(bill | credit)
            self.assertAlmostEqual(self._return("t5018").slip_ids.amount_reported, 1000)

    def test_bank_reconciliation_does_not_count_group_twice(self):
        with self._without_entries():
            bill = self._fee_bill(self.contractor_a, "2026-03-01", 1000)
            credit = self._bill(self.contractor_a, "2026-03-02", [(200, self.goods_product, None)], move_type="in_refund")
            self._group(bill | credit)
            (bill | credit).line_ids.filtered(lambda line: line.display_type == "payment_term").reconcile()
            self.pay_with_statement_line(bill, self.moveless_journal.id, "2026-03-16", -800)
            self.assertAlmostEqual(self._return().slip_ids.amount_reported, 1000)

    def test_future_ambiguous_group_does_not_block_current_year(self):
        with self._without_entries():
            self._pay(self._fee_bill(self.contractor_a, "2026-02-01", 2000), "2026-02-15")
            bill = self._fee_bill(self.contractor_a, "2026-03-01", 1000)
            credit = self._bill(self.contractor_a, "2026-03-02", [(200, self.goods_product, None)], move_type="in_refund")
            self._group(bill | credit, amount=400, date="2027-03-15")
            self.assertAlmostEqual(self._return().slip_ids.amount_reported, 2000)

    def test_ambiguous_group_blocks_finalizing_an_existing_snapshot(self):
        with self._without_entries():
            self._pay(self._fee_bill(self.contractor_a, "2026-02-01", 2000), "2026-02-15")
            record = self._return()
            bill = self._fee_bill(self.contractor_a, "2026-03-01", 1000)
            credit = self._bill(self.contractor_a, "2026-03-02", [(200, self.goods_product, None)], move_type="in_refund")
            self._group(bill | credit, amount=400)
            with self.assertRaisesRegex(UserError, "journal entry"):
                self._finalize(record)
            self.assertEqual(record.state, "draft")

    def test_t5018_ambiguous_whole_bill_credit_requires_reconciliation(self):
        with self._without_entries():
            bill = self._bill(self.sub_corp, "2026-03-01", [(1000, self.construction_account, None), (800, self.goods_product, None)])
            other = self._bill(self.sub_corp, "2026-03-02", [(500, self.construction_account, None)])
            credit = self._bill(self.sub_corp, "2026-03-03", [(200, self.goods_product, None)], move_type="in_refund")
            self._group(bill | other | credit)
            with self.assertRaisesRegex(UserError, "journal entry"):
                self._return("t5018")

    def test_overlapping_payments_require_reconciled_allocation(self):
        with self._without_entries():
            bill = self._fee_bill(self.contractor_a, "2026-03-01", 1000)
            credit = self._bill(self.contractor_a, "2026-03-02", [(200, self.goods_product, None)], move_type="in_refund")
            self._group(bill | credit, amount=400)
            self._group(bill | credit, amount=800)
            with self.assertRaisesRegex(UserError, "journal entry"):
                self._return()

    def test_t4a_threshold_keeps_500_service_bill_below_threshold(self):
        with self._without_entries():
            bill = self._fee_bill(self.contractor_a, "2026-03-01", 500)
            credit = self._bill(self.contractor_a, "2026-03-02", [(100, self.goods_product, None)], move_type="in_refund")
            self._group(bill | credit)
            self.assertFalse(self._return().slip_ids)

    def test_t5018_threshold_counts_services_with_tax(self):
        with self._without_entries():
            bill = self._bill(self.sub_corp, "2026-03-01", [(500, self.construction_account, self.gst)])
            credit = self._bill(self.sub_corp, "2026-03-02", [(100, self.goods_product, self.gst)], move_type="in_refund")
            self._group(bill | credit)
            self.assertAlmostEqual(self._return("t5018").slip_ids.amount_reported, 525)
