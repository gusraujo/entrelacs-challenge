from typing import Annotated

from fastapi import APIRouter, Query

from app.dependencies import CurrentHrUser, HrReportServiceDep
from app.domain.hr_report import MINIMUM_RESPONDENTS
from app.schemas.hr import TeamResponse, WellbeingOverview

router = APIRouter(prefix="/api/hr", tags=["hr"])


@router.get("/teams")
def list_teams(hr_user: CurrentHrUser, reports: HrReportServiceDep) -> list[TeamResponse]:
    return [TeamResponse.model_validate(team) for team in reports.list_teams(hr_user)]


@router.get("/overview")
def wellbeing_overview(
    hr_user: CurrentHrUser,
    reports: HrReportServiceDep,
    team_id: Annotated[int | None, Query(gt=0)] = None,
) -> WellbeingOverview:
    """There is no organization parameter: the HR user's own organization is the only possible scope."""
    overview = reports.overview(hr_user, team_id)
    summary = overview.summary
    return WellbeingOverview(
        reporting_month=overview.month.label,
        organization_name=overview.organization_name,
        team=TeamResponse.model_validate(overview.team) if overview.team else None,
        eligible_employees=summary.eligible_employees,
        respondents=summary.respondents,
        participation_percent=summary.participation_percent,
        average_score=summary.average_score,
        average_withheld=summary.average_withheld,
        minimum_respondents=MINIMUM_RESPONDENTS,
    )
