"""Aggregated wellbeing results for HR. Nothing here returns an individual answer, score or identity."""

from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import distinct_on
from sqlalchemy.orm import Session

from app.errors import NotFound
from app.models import Checkin, CheckinStatus, Role, Team, User
from app.scoring import average_score, participation_percent

MINIMUM_RESPONDENTS = 5


@dataclass(frozen=True)
class ReportingMonth:
    label: str
    starts_at: datetime
    ends_at: datetime

    @classmethod
    def parse(cls, label: str) -> "ReportingMonth":
        """'2026-11' becomes the UTC range [2026-11-01, 2026-12-01)."""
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


def find_team_in_organization(db: Session, organization_id: int, team_id: int) -> Team:
    team = db.scalar(select(Team).where(Team.id == team_id, Team.organization_id == organization_id))
    if team is None:
        raise NotFound("Team not found")
    return team


def summarize(db: Session, organization_id: int, team_id: int | None, month: ReportingMonth) -> WellbeingSummary:
    in_scope = [User.organization_id == organization_id, User.role == Role.employee]
    if team_id is not None:
        in_scope.append(User.team_id == team_id)

    eligible_employees = db.scalar(select(func.count()).select_from(User).where(*in_scope)) or 0

    # One row per employee: their most recent submission inside the month. Drafts are never included.
    latest_score_per_employee = (
        select(Checkin.score)
        .join(User, User.id == Checkin.user_id)
        .where(
            *in_scope,
            Checkin.status == CheckinStatus.submitted,
            Checkin.submitted_at >= month.starts_at,
            Checkin.submitted_at < month.ends_at,
        )
        .ext(distinct_on(Checkin.user_id))
        .order_by(Checkin.user_id, Checkin.submitted_at.desc(), Checkin.id.desc())
    )
    scores = [score for score in db.scalars(latest_score_per_employee) if score is not None]
    enough_respondents = len(scores) >= MINIMUM_RESPONDENTS

    return WellbeingSummary(
        eligible_employees=eligible_employees,
        respondents=len(scores),
        participation_percent=participation_percent(len(scores), eligible_employees),
        average_score=average_score(scores) if enough_respondents else None,
    )
