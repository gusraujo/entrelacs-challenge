from typing import Annotated

from fastapi import APIRouter, Query
from sqlalchemy import select

from app.config import get_settings
from app.dependencies import CurrentHrUser, DatabaseSession
from app.models import Organization, Team
from app.schemas import TeamResponse, WellbeingOverview
from app.domain.hr_report import MINIMUM_RESPONDENTS, ReportingMonth
from app.services import hr_report

router = APIRouter(prefix="/api/hr", tags=["hr"])


@router.get("/teams")
def list_teams(hr_user: CurrentHrUser, db: DatabaseSession) -> list[TeamResponse]:
    teams = db.scalars(select(Team).where(Team.organization_id == hr_user.organization_id).order_by(Team.name))
    return [TeamResponse.model_validate(team) for team in teams]


@router.get("/overview")
def wellbeing_overview(
    hr_user: CurrentHrUser,
    db: DatabaseSession,
    team_id: Annotated[int | None, Query(gt=0)] = None,
) -> WellbeingOverview:
    """Always scoped to the HR user's own organization; there is no parameter to choose another one."""
    organization_id = hr_user.organization_id
    team = hr_report.find_team_in_organization(db, organization_id, team_id) if team_id else None
    month = ReportingMonth.parse(get_settings().reporting_month)
    summary = hr_report.summarize(db, organization_id, team.id if team else None, month)

    return WellbeingOverview(
        reporting_month=month.label,
        organization_name=db.get_one(Organization, organization_id).name,
        team=TeamResponse.model_validate(team) if team else None,
        eligible_employees=summary.eligible_employees,
        respondents=summary.respondents,
        participation_percent=summary.participation_percent,
        average_score=summary.average_score,
        average_withheld=summary.average_withheld,
        minimum_respondents=MINIMUM_RESPONDENTS,
    )
