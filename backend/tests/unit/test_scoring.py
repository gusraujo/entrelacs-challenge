from decimal import Decimal

import pytest

from app.scoring import average_score, checkin_score, participation_percent


@pytest.mark.parametrize(
    ("connected", "supported", "workload", "expected_score"),
    [
        (0, 0, 0, "0.0"),
        (10, 10, 10, "100.0"),
        (7, 8, 9, "80.0"),
        (1, 0, 0, "3.3"),
        (1, 1, 0, "6.7"),
        (9, 4, 6, "63.3"),
        (5, 6, 6, "56.7"),
    ],
)
def test_score_is_the_mean_of_the_answers_times_ten_with_one_decimal(connected, supported, workload, expected_score):
    assert checkin_score(connected, supported, workload) == Decimal(expected_score)


def test_average_rounds_halves_up_instead_of_to_the_nearest_even_digit():
    # Python's built-in round(72.25, 1) would give 72.2.
    assert average_score([Decimal("72.2"), Decimal("72.3")]) == Decimal("72.3")


def test_average_of_several_scores():
    assert average_score([Decimal("60.0"), Decimal("63.3"), Decimal("56.7")]) == Decimal("60.0")


def test_average_of_no_scores_is_none():
    assert average_score([]) is None


@pytest.mark.parametrize(
    ("respondents", "eligible", "expected"),
    [(6, 7, Decimal("85.7")), (0, 3, Decimal("0.0")), (5, 5, Decimal("100.0")), (0, 0, None)],
)
def test_participation_percent(respondents, eligible, expected):
    assert participation_percent(respondents, eligible) == expected
