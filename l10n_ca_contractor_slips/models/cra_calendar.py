# Copyright 2026 Solvync Inc.
# License LGPL-3.0 (https://www.gnu.org/licenses/lgpl-3.0).
from datetime import date, timedelta

from dateutil.easter import easter


def _monday(year, month, occurrence):
    first = date(year, month, 1)
    return first + timedelta(days=(7 - first.weekday()) % 7 + 7 * (occurrence - 1))


def _holidays(year, province):
    """CRA's listed public holidays, including Quebec and civic-holiday differences."""
    days = {easter(year) - timedelta(days=2), easter(year) + timedelta(days=1),
            _monday(year, 9, 1), _monday(year, 10, 2)}
    may_25 = date(year, 5, 25)
    days.add(may_25 - timedelta(days=may_25.weekday() or 7))
    fixed = [date(year, 1, 1), date(year, 7, 1), date(year, 11, 11),
             date(year, 12, 25), date(year, 12, 26)]
    if year >= 2021:
        fixed.append(date(year, 9, 30))
    if province == "QC":
        fixed.append(date(year, 6, 24))
    else:
        days.add(_monday(year, 8, 1))
    days.update(fixed)
    for holiday in sorted(fixed):
        observed = holiday
        if holiday.weekday() >= 5:
            while observed.weekday() >= 5 or observed in days:
                observed += timedelta(days=1)
            days.add(observed)
    return days


def filing_business_day(due, province=None):
    """Move a filing date past weekends and CRA-listed holidays."""
    while due.weekday() >= 5 or due in _holidays(due.year, province):
        due += timedelta(days=1)
    return due
