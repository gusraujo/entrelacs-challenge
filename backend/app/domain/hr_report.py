from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal

from app.domain.rounding import round_to_one_decimal

# Below this many respondents the average is hidden, so no one can be singled out.
MINIMUM_RESPONDENTS = 5


@dataclass(frozen=True)
class ReportingMonth:
    label: str
    starts_at: datetime
    ends_at: datetime

    @classmethod
    def parse(cls, label: str) -> "ReportingMonth":
        """'2026-11' becomes the UTC range from 2026-11-01 up to, but not including, 2026-12-01."""
        starts_at = datetime.strptime(label, "%Y-%m").replace(tzinfo=UTC)
        if starts_at.month == 12:
            ends_at = starts_at.replace(year=starts_at.year + 1, month=1)
        else:
            ends_at = starts_at.replace(month=starts_at.month + 1)
        return cls(label, starts_at, ends_at)


@dataclass(frozen=True)
class WellbeingSummary:
    eligible_employees: int
    respondents: int
    participation_percent: Decimal | None
    average_score: Decimal | None

    @property
    def average_withheld(self) -> bool:
        return self.respondents < MINIMUM_RESPONDENTS

    @classmethod
    def from_scores(cls, eligible_employees: int, latest_scores: list[Decimal]) -> "WellbeingSummary":
        """latest_scores holds exactly one score per respondent: their latest submission of the month."""
        respondents = len(latest_scores)

        participation = None
        if eligible_employees > 0:
            participation = round_to_one_decimal(Decimal(respondents) * 100 / eligible_employees)

        average = None
        if respondents >= MINIMUM_RESPONDENTS:
            average = round_to_one_decimal(sum(latest_scores, Decimal(0)) / respondents)

        return cls(eligible_employees, respondents, participation, average)
