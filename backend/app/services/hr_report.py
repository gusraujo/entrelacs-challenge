"""Aggregated wellbeing results for HR. Nothing here returns an individual answer, score or identity."""

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import distinct_on
from sqlalchemy.orm import Session

from app.domain.errors import NotFound
from app.domain.checkins import CheckinStatus
from app.domain.roles import Role
from app.models import Checkin, Team, User
from app.domain.hr_report import ReportingMonth, WellbeingSummary

def find_team_in_organization(db: Session, organization_id: int, team_id: int) -> Team:
    team = db.scalar(select(Team).where(Team.id == team_id, Team.organization_id == organization_id))
    if team is None:
        raise NotFound("Team not found")
    return team


def summarize(db: Session, organization_id: int, team_id: int | None, month: ReportingMonth) -> WellbeingSummary:
    in_scope = [User.organization_id == organization_id, User.role == Role.EMPLOYEE]
    if team_id is not None:
        in_scope.append(User.team_id == team_id)

    eligible_employees = db.scalar(select(func.count()).select_from(User).where(*in_scope)) or 0

    # One row per employee: their most recent submission inside the month. Drafts are never included.
    latest_score_per_employee = (
        select(Checkin.score)
        .join(User, User.id == Checkin.user_id)
        .where(
            *in_scope,
            Checkin.status == CheckinStatus.SUBMITTED,
            Checkin.submitted_at >= month.starts_at,
            Checkin.submitted_at < month.ends_at,
        )
        .ext(distinct_on(Checkin.user_id))
        .order_by(Checkin.user_id, Checkin.submitted_at.desc(), Checkin.id.desc())
    )
    scores = [score for score in db.scalars(latest_score_per_employee) if score is not None]
    return WellbeingSummary.from_scores(eligible_employees, scores)
