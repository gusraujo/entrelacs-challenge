from decimal import ROUND_HALF_UP, Decimal


def round_to_one_decimal(value: Decimal) -> Decimal:
    """Rounds halves up: 72.25 becomes 72.3. Python's built-in round() would give 72.2."""
    return value.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
