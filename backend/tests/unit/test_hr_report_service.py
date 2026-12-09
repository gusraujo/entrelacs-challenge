from decimal import Decimal

import pytest

from app.domain.errors import NotFound
from app.domain.hr_report import ReportingMonth
from app.models import Organization, Team, User
from app.services.hr_report_service import HrReportService
from tests.unit.fakes import InMemoryCheckins, InMemoryOrganizations, InMemoryTeams, InMemoryUsers

LUMEN, HARBOR = Organization(id=1, name="Lumen Works"), Organization(id=2, name="Harbor & Pine")
ENGINEERING, SALES = Team(id=10, organization_id=1, name="Engineering"), Team(id=20, organization_id=2, name="Sales")
LUMEN_HR = User(id=100, role="hr", organization_id=1, team_id=None)
NOVEMBER = ReportingMonth.parse("2026-11")


def employees(count: int, team: Team) -> list[User]:
    return [
        User(id=team.id * 100 + n, role="employee", organization_id=team.organization_id, team_id=team.id)
        for n in range(count)
    ]


def make_service(scores_by_scope: dict) -> tuple[HrReportService, InMemoryCheckins]:
    checkins = InMemoryCheckins(scores_by_scope)
    service = HrReportService(
        users=InMemoryUsers(LUMEN_HR, *employees(6, ENGINEERING), *employees(5, SALES)),
        teams=InMemoryTeams(ENGINEERING, SALES),
        organizations=InMemoryOrganizations(LUMEN, HARBOR),
        checkins=checkins,
        month=NOVEMBER,
    )
    return service, checkins


def test_overview_combines_eligible_employees_and_latest_scores():
    five_scores = [Decimal("80.0")] * 5
    service, checkins = make_service({(1, None): five_scores})

    overview = service.overview(LUMEN_HR)

    assert overview.organization_name == "Lumen Works"
    assert overview.summary.eligible_employees == 6  # the HR user is not counted
    assert overview.summary.respondents == 5
    assert overview.summary.average_score == Decimal("80.0")
    assert checkins.months_asked == [NOVEMBER]


def test_small_teams_get_no_average():
    service, _ = make_service({(1, 10): [Decimal("90.0")] * 4})
    summary = service.overview(LUMEN_HR, team_id=10).summary
    assert summary.respondents == 4
    assert summary.average_score is None


def test_hr_cannot_open_a_team_from_another_organization():
    service, _ = make_service({})
    with pytest.raises(NotFound):
        service.overview(LUMEN_HR, team_id=SALES.id)


def test_hr_lists_only_their_own_teams():
    service, _ = make_service({})
    assert [team.name for team in service.list_teams(LUMEN_HR)] == ["Engineering"]
