from datetime import UTC, datetime
from decimal import Decimal

from app.services.hr_report import MINIMUM_RESPONDENTS, ReportingMonth, WellbeingSummary


def test_reporting_month_covers_the_whole_calendar_month_in_utc():
    month = ReportingMonth.parse("2026-11")
    assert month.starts_at == datetime(2026, 11, 1, tzinfo=UTC)
    assert month.ends_at == datetime(2026, 12, 1, tzinfo=UTC)


def test_reporting_month_rolls_over_the_year_in_december():
    assert ReportingMonth.parse("2026-12").ends_at == datetime(2027, 1, 1, tzinfo=UTC)


def _summary(respondents: int) -> WellbeingSummary:
    return WellbeingSummary(
        eligible_employees=10, respondents=respondents, participation_percent=Decimal(0), average_score=None
    )


def test_the_threshold_is_five_respondents():
    assert MINIMUM_RESPONDENTS == 5
    assert _summary(4).average_withheld
    assert not _summary(5).average_withheld
