from decimal import Decimal

import pytest

from app.domain.checkins import Answers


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
    assert Answers(connected, supported, workload).score() == Decimal(expected_score)
