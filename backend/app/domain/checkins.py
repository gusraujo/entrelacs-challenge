from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum

from app.domain.rounding import round_to_one_decimal


class CheckinStatus(StrEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"


@dataclass(frozen=True)
class Answers:
    """A complete check-in. Each answer goes from 0 (not at all) to 10 (completely)."""

    connected: int
    supported: int
    workload: int

    def score(self) -> Decimal:
        """The mean of the three answers, times 10, rounded to one decimal place."""
        total = Decimal(self.connected + self.supported + self.workload)
        return round_to_one_decimal(total * 10 / 3)
