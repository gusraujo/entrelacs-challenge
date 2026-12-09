from collections.abc import Iterable
from decimal import ROUND_HALF_UP, Decimal

ONE_DECIMAL = Decimal("0.1")


def round_one_decimal(value: Decimal) -> Decimal:
    """Half-up rounding. Python's round() uses banker's rounding (72.25 -> 72.2)."""
    return value.quantize(ONE_DECIMAL, rounding=ROUND_HALF_UP)


def checkin_score(connected: int, supported: int, workload: int) -> Decimal:
    """Mean of the three answers, times 10, rounded to one decimal place."""
    total = Decimal(connected + supported + workload)
    return round_one_decimal(total * 10 / 3)


def average_score(scores: Iterable[Decimal]) -> Decimal | None:
    values = list(scores)
    if not values:
        return None
    return round_one_decimal(sum(values, Decimal(0)) / len(values))


def participation_percent(respondents: int, eligible: int) -> Decimal | None:
    if eligible == 0:
        return None
    return round_one_decimal(Decimal(respondents) * 100 / eligible)
