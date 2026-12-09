"""Who can see what. Identity, role and organization always come from the signed-in user."""

import pytest

pytestmark = pytest.mark.usefixtures("seeded")

ANA = "ana@lumen.example"  # Lumen Works, Engineering, has submitted check-ins
BRUNO = "bruno@lumen.example"  # Lumen Works, Engineering, has an open draft
OLIVIA = "olivia@harbor.example"  # Harbor & Pine, Sales
LUMEN_HR = "hr@lumen.example"
HARBOR_HR = "hr@harbor.example"


def team_id(client, headers, name: str) -> int:
    teams = client.get("/api/hr/teams", headers=headers).json()
    return next(team["id"] for team in teams if team["name"] == name)


def test_wrong_password_and_unknown_email_get_the_same_answer(client):
    wrong_password = client.post("/api/auth/login", json={"email": ANA, "password": "nope"})
    unknown_email = client.post("/api/auth/login", json={"email": "nobody@lumen.example", "password": "nope"})
    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()


@pytest.mark.parametrize("path", ["/api/auth/me", "/api/checkins", "/api/hr/overview", "/api/hr/teams"])
def test_every_endpoint_needs_a_signed_in_user(client, path):
    assert client.get(path).status_code == 401


def test_a_forged_token_is_rejected(client):
    assert client.get("/api/checkins", headers={"Authorization": "Bearer forged.token.value"}).status_code == 401


def test_profile_comes_from_the_database(client, sign_in):
    assert client.get("/api/auth/me", headers=sign_in(LUMEN_HR)).json() == {
        "full_name": "Helena Ward",
        "email": LUMEN_HR,
        "role": "hr",
        "organization_name": "Lumen Works",
        "team_name": None,
    }


def test_employees_cannot_open_hr_results(client, sign_in):
    headers = sign_in(ANA)
    assert client.get("/api/hr/overview", headers=headers).status_code == 403
    assert client.get("/api/hr/teams", headers=headers).status_code == 403


def test_hr_users_cannot_open_individual_checkins(client, sign_in):
    ana_checkin_id = client.get("/api/checkins", headers=sign_in(ANA)).json()["submitted"][0]["id"]
    headers = sign_in(LUMEN_HR)
    assert client.get("/api/checkins", headers=headers).status_code == 403
    assert client.post("/api/checkins", headers=headers).status_code == 403
    assert client.get(f"/api/checkins/{ana_checkin_id}", headers=headers).status_code == 403


@pytest.mark.parametrize("intruder", [ANA, OLIVIA], ids=["same-organization", "other-organization"])
def test_employees_cannot_read_or_change_someone_elses_checkin(client, sign_in, intruder):
    bruno_draft = client.get("/api/checkins", headers=sign_in(BRUNO)).json()["draft"]
    url = f"/api/checkins/{bruno_draft['id']}"
    headers = sign_in(intruder)

    assert client.get(url, headers=headers).status_code == 404
    assert client.patch(url, json={"connected": 0}, headers=headers).status_code == 404
    answers = {"connected": 0, "supported": 0, "workload": 0}
    assert client.post(f"{url}/submit", json=answers, headers=headers).status_code == 404

    assert client.get("/api/checkins", headers=sign_in(BRUNO)).json()["draft"] == bruno_draft


def test_employees_list_only_their_own_checkins(client, sign_in):
    ana_ids = {c["id"] for c in client.get("/api/checkins", headers=sign_in(ANA)).json()["submitted"]}
    olivia_ids = {c["id"] for c in client.get("/api/checkins", headers=sign_in(OLIVIA)).json()["submitted"]}
    assert len(ana_ids) == 3
    assert len(olivia_ids) == 2
    assert ana_ids.isdisjoint(olivia_ids)


def test_hr_users_see_only_their_own_organizations_teams(client, sign_in):
    lumen_teams = {team["name"] for team in client.get("/api/hr/teams", headers=sign_in(LUMEN_HR)).json()}
    harbor_teams = {team["name"] for team in client.get("/api/hr/teams", headers=sign_in(HARBOR_HR)).json()}
    assert lumen_teams == {"Engineering", "Design", "Operations", "Research"}
    assert harbor_teams == {"Sales", "Support"}


def test_hr_users_cannot_ask_for_another_organizations_team(client, sign_in):
    harbor_sales = team_id(client, sign_in(HARBOR_HR), "Sales")
    response = client.get("/api/hr/overview", params={"team_id": harbor_sales}, headers=sign_in(LUMEN_HR))
    assert response.status_code == 404


def test_extra_organization_parameters_are_ignored(client, sign_in):
    headers = sign_in(LUMEN_HR)
    normal = client.get("/api/hr/overview", headers=headers).json()
    tampered = client.get("/api/hr/overview", params={"organization_id": 2}, headers=headers).json()
    assert tampered == normal
    assert normal["organization_name"] == "Lumen Works"


def test_hr_results_contain_no_individual_data(client, sign_in):
    headers = sign_in(LUMEN_HR)
    for params in ({}, {"team_id": team_id(client, headers, "Engineering")}):
        body = client.get("/api/hr/overview", params=params, headers=headers).json()
        assert set(body) == {
            "reporting_month",
            "organization_name",
            "team",
            "eligible_employees",
            "respondents",
            "participation_percent",
            "average_score",
            "average_withheld",
            "minimum_respondents",
        }
        assert body["team"] is None or set(body["team"]) == {"id", "name"}
