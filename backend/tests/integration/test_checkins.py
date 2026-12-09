import pytest

pytestmark = pytest.mark.usefixtures("seeded")

MARTA = "marta@lumen.example"  # no check-ins yet
LUCAS = "lucas@lumen.example"  # open draft with answers (4, 5, empty)


def open_draft(client, headers) -> dict:
    return client.get("/api/checkins", headers=headers).json()["draft"]


def answers_of(checkin: dict) -> tuple:
    return checkin["connected"], checkin["supported"], checkin["workload"]


def test_a_partial_draft_survives_signing_in_again(client, sign_in):
    headers = sign_in(MARTA)
    started = client.post("/api/checkins", headers=headers)
    assert started.status_code == 201
    draft_id = started.json()["id"]

    client.patch(f"/api/checkins/{draft_id}", json={"connected": 7}, headers=headers)
    client.patch(f"/api/checkins/{draft_id}", json={"workload": 3}, headers=headers)

    resumed = open_draft(client, sign_in(MARTA))
    assert resumed["id"] == draft_id
    assert answers_of(resumed) == (7, None, 3)
    assert resumed["status"] == "draft"
    assert resumed["score"] is None


def test_starting_again_returns_the_open_draft(client, sign_in):
    headers = sign_in(LUCAS)
    again = client.post("/api/checkins", headers=headers)
    assert again.status_code == 200
    assert again.json()["id"] == open_draft(client, headers)["id"]


def test_submitting_scores_on_the_server(client, sign_in):
    headers = sign_in(LUCAS)
    draft_id = open_draft(client, headers)["id"]

    response = client.post(
        f"/api/checkins/{draft_id}/submit", json={"connected": 9, "supported": 4, "workload": 6}, headers=headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "submitted"
    assert response.json()["score"] == 63.3
    mine = client.get("/api/checkins", headers=headers).json()
    assert mine["draft"] is None
    assert mine["submitted"][0]["id"] == draft_id


@pytest.mark.parametrize(
    "answers",
    [
        {"connected": 11, "supported": 5, "workload": 5},
        {"connected": 5, "supported": 5},
        {"connected": 1, "supported": 1, "workload": 1, "score": 100},
    ],
    ids=["out-of-range", "incomplete", "client-supplied-score"],
)
def test_a_rejected_submission_leaves_the_draft_untouched(client, sign_in, answers):
    headers = sign_in(LUCAS)
    before = open_draft(client, headers)

    response = client.post(f"/api/checkins/{before['id']}/submit", json=answers, headers=headers)

    assert response.status_code == 422
    assert open_draft(client, headers) == before


def test_a_submitted_checkin_is_final(client, sign_in):
    headers = sign_in(LUCAS)
    checkin_id = open_draft(client, headers)["id"]
    answers = {"connected": 5, "supported": 5, "workload": 5}
    assert client.post(f"/api/checkins/{checkin_id}/submit", json=answers, headers=headers).status_code == 200

    submit_again = client.post(f"/api/checkins/{checkin_id}/submit", json={**answers, "connected": 10}, headers=headers)
    edit = client.patch(f"/api/checkins/{checkin_id}", json={"connected": 10}, headers=headers)

    assert submit_again.status_code == edit.status_code == 409
    stored = client.get(f"/api/checkins/{checkin_id}", headers=headers).json()
    assert (stored["connected"], stored["score"]) == (5, 50.0)
    assert len(client.get("/api/checkins", headers=headers).json()["submitted"]) == 1


def test_a_new_checkin_can_start_after_submitting(client, sign_in):
    headers = sign_in(LUCAS)
    first_id = open_draft(client, headers)["id"]
    client.post(f"/api/checkins/{first_id}/submit", json={"connected": 5, "supported": 5, "workload": 5}, headers=headers)

    second = client.post("/api/checkins", headers=headers)

    assert second.status_code == 201
    assert second.json()["id"] != first_id
