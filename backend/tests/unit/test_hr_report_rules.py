from datetime import UTC, datetime
from decimal import Decimal

import pytest

from app.domain.hr_report import MINIMUM_RESPONDENTS, ReportingMonth, WellbeingSummary


def scores(*values: str) -> list[Decimal]:
    return [Decimal(value) for value in values]


def test_reporting_month_covers_the_whole_calendar_month_in_utc():
    month = ReportingMonth.parse("2026-11")
    assert month.starts_at == datetime(2026, 11, 1, tzinfo=UTC)
    assert month.ends_at == datetime(2026, 12, 1, tzinfo=UTC)


def test_reporting_month_rolls_over_the_year_in_december():
    assert ReportingMonth.parse("2026-12").ends_at == datetime(2027, 1, 1, tzinfo=UTC)


def test_the_average_needs_at_least_five_respondents():
    assert MINIMUM_RESPONDENTS == 5

    four = WellbeingSummary.from_scores(10, scores("80.0", "80.0", "80.0", "80.0"))
    five = WellbeingSummary.from_scores(10, scores("80.0", "80.0", "80.0", "80.0", "80.0"))

    assert four.average_score is None and four.average_withheld
    assert five.average_score == Decimal("80.0") and not five.average_withheld


def test_the_average_rounds_halves_up_instead_of_to_the_nearest_even_digit():
    # The seeded Lumen Works scores: 570.0 / 8 = 71.25 exactly.
    summary = WellbeingSummary.from_scores(14, scores("80.0", "70.0", "80.0", "60.0", "56.7", "93.3", "60.0", "70.0"))
    assert summary.average_score == Decimal("71.3")  # Python's round(71.25, 1) would give 71.2


@pytest.mark.parametrize(
    ("respondents", "eligible", "expected"),
    [(6, 7, Decimal("85.7")), (0, 3, Decimal("0.0")), (5, 5, Decimal("100.0")), (0, 0, None)],
)
def test_participation_is_respondents_over_eligible_employees(respondents, eligible, expected):
    summary = WellbeingSummary.from_scores(eligible, scores(*["50.0"] * respondents))
    assert summary.participation_percent == expected


def test_no_respondents_means_no_average():
    summary = WellbeingSummary.from_scores(3, [])
    assert summary.respondents == 0
    assert summary.average_score is None
