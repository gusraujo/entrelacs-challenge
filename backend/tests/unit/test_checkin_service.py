from decimal import Decimal

import pytest

from app.domain.checkins import Answers
from app.domain.errors import AlreadySubmitted, NotFound
from app.models import User
from app.services.checkin_service import CheckinService
from tests.unit.fakes import InMemoryCheckins

ANA = User(id=1, role="employee", organization_id=1, team_id=1)
BRUNO = User(id=2, role="employee", organization_id=1, team_id=1)


@pytest.fixture
def service() -> CheckinService:
    return CheckinService(InMemoryCheckins())


def test_starting_twice_returns_the_same_draft(service):
    first, created_first = service.start(ANA)
    second, created_second = service.start(ANA)
    assert (created_first, created_second) == (True, False)
    assert first.id == second.id


def test_a_draft_keeps_partial_answers(service):
    draft, _ = service.start(ANA)
    service.save_draft(ANA, draft.id, {"connected": 7})
    saved = service.save_draft(ANA, draft.id, {"workload": 3})
    assert (saved.connected, saved.supported, saved.workload) == (7, None, 3)


def test_submitting_stores_the_score_calculated_by_the_service(service):
    draft, _ = service.start(ANA)
    submitted = service.submit(ANA, draft.id, Answers(9, 4, 6))
    assert submitted.status == "submitted"
    assert submitted.score == Decimal("63.3")


def test_a_submitted_checkin_cannot_change(service):
    draft, _ = service.start(ANA)
    service.submit(ANA, draft.id, Answers(5, 5, 5))

    with pytest.raises(AlreadySubmitted):
        service.submit(ANA, draft.id, Answers(10, 10, 10))
    with pytest.raises(AlreadySubmitted):
        service.save_draft(ANA, draft.id, {"connected": 10})


def test_nobody_can_reach_someone_elses_checkin(service):
    draft, _ = service.start(ANA)
    with pytest.raises(NotFound):
        service.get_mine(BRUNO, draft.id)
    with pytest.raises(NotFound):
        service.save_draft(BRUNO, draft.id, {"connected": 0})
    with pytest.raises(NotFound):
        service.submit(BRUNO, draft.id, Answers(0, 0, 0))


def test_list_separates_the_open_draft_from_submitted_checkins(service):
    first, _ = service.start(ANA)
    service.submit(ANA, first.id, Answers(5, 5, 5))
    second, _ = service.start(ANA)

    mine = service.list_mine(ANA)

    assert mine.draft.id == second.id
    assert [c.id for c in mine.submitted] == [first.id]
    assert service.list_mine(BRUNO).draft is None
