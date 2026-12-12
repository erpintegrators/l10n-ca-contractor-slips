# Copyright 2026 Solvync Inc.
# License LGPL-3.0 (https://www.gnu.org/licenses/lgpl-3.0).
from datetime import date

from odoo.tests import tagged

from ..models.cra_calendar import filing_business_day
from .common import L10nCaSlipsCommon


@tagged("post_install", "-at_install")
class TestFilingCalendar(L10nCaSlipsCommon):

    def test_t4a_weekend_rolls_into_march(self):
        self.assertEqual(self._return(compute=False).due_date, date(2027, 3, 1))

    def test_cra_holidays_and_observed_days(self):
        for start, expected in [(date(2026, 4, 3), date(2026, 4, 7)),
                                (date(2026, 5, 18), date(2026, 5, 19)),
                                (date(2026, 7, 1), date(2026, 7, 2)),
                                (date(2026, 9, 30), date(2026, 10, 1)),
                                (date(2026, 12, 25), date(2026, 12, 29)),
                                (date(2027, 12, 25), date(2027, 12, 29)),
                                (date(2022, 12, 25), date(2022, 12, 28))]:
            with self.subTest(start=start):
                self.assertEqual(filing_business_day(start, "AB"), expected)

    def test_quebec_and_civic_holidays_use_payer_province(self):
        self.assertEqual(filing_business_day(date(2026, 6, 24), "QC"), date(2026, 6, 25))
        self.assertEqual(filing_business_day(date(2026, 6, 24), "AB"), date(2026, 6, 24))
        self.assertEqual(filing_business_day(date(2026, 8, 3), "QC"), date(2026, 8, 3))
        self.assertEqual(filing_business_day(date(2026, 8, 3), "AB"), date(2026, 8, 4))

    def test_t5018_due_date_uses_payer_province(self):
        record = self._return("t5018", compute=False)
        record.write({"date_from": "2026-01-01", "date_to": "2026-02-03"})
        self.assertEqual(record.due_date, date(2026, 8, 4))
        self.company.state_id = self.env.ref("base.state_ca_qc")
        self.assertEqual(record.due_date, date(2026, 8, 3))

    def test_regular_business_day_is_unchanged(self):
        self.assertEqual(filing_business_day(date(2026, 12, 15), "AB"), date(2026, 12, 15))
