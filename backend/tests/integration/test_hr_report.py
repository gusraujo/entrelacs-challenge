from datetime import UTC, datetime

import pytest

LUMEN_HR = "hr@lumen.example"
HARBOR_HR = "hr@harbor.example"


def november(day: int, hour: int = 12) -> datetime:
    return datetime(2026, 11, day, hour, tzinfo=UTC)


def overview(client, headers, team_name: str | None = None) -> dict:
    params = {}
    if team_name:
        teams = client.get("/api/hr/teams", headers=headers).json()
        params["team_id"] = next(team["id"] for team in teams if team["name"] == team_name)
    response = client.get("/api/hr/overview", params=params, headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


@pytest.mark.usefixtures("seeded")
@pytest.mark.parametrize(
    ("hr_email", "team", "eligible", "respondents", "participation", "average"),
    [
        (LUMEN_HR, None, 14, 8, 57.1, 71.3),
        (LUMEN_HR, "Engineering", 7, 6, 85.7, 73.3),
        (LUMEN_HR, "Design", 4, 2, 50.0, None),
        (LUMEN_HR, "Operations", 3, 0, 0.0, None),
        (LUMEN_HR, "Research", 0, 0, None, None),
        (HARBOR_HR, None, 8, 6, 75.0, 67.2),
        (HARBOR_HR, "Sales", 5, 5, 100.0, 70.7),
        (HARBOR_HR, "Support", 3, 1, 33.3, None),
    ],
)
def test_seeded_dashboard_matches_the_documented_values(
    client, sign_in, hr_email, team, eligible, respondents, participation, average
):
    body = overview(client, sign_in(hr_email), team)
    assert body["reporting_month"] == "2026-11"
    assert body["eligible_employees"] == eligible
    assert body["respondents"] == respondents
    assert body["participation_percent"] == participation
    assert body["average_score"] == average
    assert body["average_withheld"] is (average is None)


@pytest.fixture
def team_of_five(scenario):
    organization = scenario.organization("Scenario Org")
    team = scenario.team(organization, "Scenario Team")
    hr_user = scenario.hr_user(organization)
    employees = [scenario.employee(organization, team) for _ in range(5)]
    return organization, hr_user, employees


def test_only_the_latest_submission_inside_the_month_counts(client, sign_in, scenario, team_of_five):
    _, hr_user, (employee, *colleagues) = team_of_five
    scenario.submitted_checkin(employee, datetime(2026, 10, 31, 23, 59, tzinfo=UTC), (0, 0, 0))  # before the month
    scenario.submitted_checkin(employee, november(1, hour=0), (2, 2, 2))  # replaced by the next one
    scenario.submitted_checkin(employee, november(30, hour=23), (10, 10, 10))  # latest in the month: 100.0
    scenario.submitted_checkin(employee, datetime(2026, 12, 1, tzinfo=UTC), (1, 1, 1))  # after the month
    scenario.draft_checkin(employee, (0, 0, 0))  # drafts never count
    for colleague in colleagues:
        scenario.submitted_checkin(colleague, november(10), (5, 5, 5))  # 50.0 each
    scenario.save()

    body = overview(client, sign_in(hr_user.email))

    assert body["respondents"] == 5
    assert body["average_score"] == 60.0  # (100 + 4 * 50) / 5


def test_repeat_submissions_count_as_one_respondent(client, sign_in, scenario, team_of_five):
    _, hr_user, employees = team_of_five
    for employee in employees:
        scenario.submitted_checkin(employee, november(3), (5, 5, 5))
        scenario.submitted_checkin(employee, november(4), (6, 6, 6))
    scenario.save()

    body = overview(client, sign_in(hr_user.email))

    assert body["respondents"] == 5
    assert body["participation_percent"] == 100.0
    assert body["average_score"] == 60.0


def test_drafts_are_not_respondents(client, sign_in, scenario, team_of_five):
    _, hr_user, employees = team_of_five
    for employee in employees:
        scenario.draft_checkin(employee, (10, 10, 10))
    scenario.save()

    body = overview(client, sign_in(hr_user.email))

    assert body["respondents"] == 0
    assert body["average_score"] is None


def test_four_respondents_hide_the_average_and_the_fifth_reveals_it(client, sign_in, scenario, team_of_five):
    _, hr_user, employees = team_of_five
    for employee in employees[:4]:
        scenario.submitted_checkin(employee, november(5), (8, 8, 8))
    scenario.save()
    headers = sign_in(hr_user.email)

    hidden = overview(client, headers, "Scenario Team")
    assert hidden["respondents"] == 4
    assert hidden["participation_percent"] == 80.0
    assert hidden["average_score"] is None
    assert hidden["average_withheld"] is True

    scenario.submitted_checkin(employees[4], november(6), (8, 8, 8))
    scenario.save()

    shown = overview(client, headers, "Scenario Team")
    assert shown["respondents"] == 5
    assert shown["average_score"] == 80.0
    assert shown["average_withheld"] is False


def test_hr_users_are_not_eligible_employees(client, sign_in, scenario, team_of_five):
    organization, hr_user, _ = team_of_five
    scenario.hr_user(organization)
    scenario.save()
    assert overview(client, sign_in(hr_user.email))["eligible_employees"] == 5


def test_a_checkin_submitted_today_does_not_change_the_fixed_month(client, sign_in, scenario, team_of_five):
    _, hr_user, employees = team_of_five
    scenario.save()
    employee = sign_in(employees[0].email)
    draft_id = client.post("/api/checkins", headers=employee).json()["id"]
    client.post(f"/api/checkins/{draft_id}/submit", json={"connected": 9, "supported": 9, "workload": 9}, headers=employee)

    assert overview(client, sign_in(hr_user.email))["respondents"] == 0
