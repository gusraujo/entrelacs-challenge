from dataclasses import dataclass

from app.domain.errors import NotFound
from app.domain.hr_report import ReportingMonth, WellbeingSummary
from app.models import Team, User
from app.repositories.checkin_repository import CheckinRepository
from app.repositories.organization_repository import OrganizationRepository
from app.repositories.team_repository import TeamRepository
from app.repositories.user_repository import UserRepository


@dataclass(frozen=True)
class HrOverview:
    month: ReportingMonth
    organization_name: str
    team: Team | None
    summary: WellbeingSummary


class HrReportService:
    """Aggregated results for HR. Always limited to the HR user's own organization."""

    def __init__(
        self,
        users: UserRepository,
        teams: TeamRepository,
        organizations: OrganizationRepository,
        checkins: CheckinRepository,
        month: ReportingMonth,
    ):
        self.users = users
        self.teams = teams
        self.organizations = organizations
        self.checkins = checkins
        self.month = month

    def list_teams(self, hr_user: User) -> list[Team]:
        return self.teams.list_for_organization(hr_user.organization_id)

    def overview(self, hr_user: User, team_id: int | None = None) -> HrOverview:
        organization_id = hr_user.organization_id
        team = None
        if team_id is not None:
            team = self.teams.find_in_organization(organization_id, team_id)
            if team is None:
                raise NotFound("Team not found")

        eligible_employees = self.users.count_employees(organization_id, team_id)
        latest_scores = self.checkins.latest_scores_in_month(organization_id, team_id, self.month)

        return HrOverview(
            month=self.month,
            organization_name=self.organizations.get(organization_id).name,
            team=team,
            summary=WellbeingSummary.from_scores(eligible_employees, latest_scores),
        )
