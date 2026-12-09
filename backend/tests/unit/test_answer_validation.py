import pytest
from pydantic import ValidationError

from app.schemas.checkins import DraftAnswers, FinalAnswers


def test_final_answers_accept_whole_numbers_from_0_to_10():
    answers = FinalAnswers.model_validate({"connected": 0, "supported": 10, "workload": 5})
    assert (answers.connected, answers.supported, answers.workload) == (0, 10, 5)


@pytest.mark.parametrize(
    "payload",
    [
        {"connected": 11, "supported": 5, "workload": 5},
        {"connected": -1, "supported": 5, "workload": 5},
        {"connected": 5.5, "supported": 5, "workload": 5},
        {"connected": "5", "supported": 5, "workload": 5},
        {"connected": True, "supported": 5, "workload": 5},
        {"connected": None, "supported": 5, "workload": 5},
        {"connected": 5, "supported": 5},
        {"connected": 5, "supported": 5, "workload": 5, "score": 100},
    ],
    ids=["above-10", "below-0", "fraction", "text", "boolean", "empty", "missing", "client-score"],
)
def test_final_answers_reject_anything_else(payload):
    with pytest.raises(ValidationError):
        FinalAnswers.model_validate(payload)


def test_draft_answers_may_be_partial():
    draft = DraftAnswers.model_validate({"connected": 7})
    assert draft.model_dump(exclude_unset=True) == {"connected": 7}


def test_draft_answers_can_clear_a_question():
    assert DraftAnswers.model_validate({"workload": None}).model_dump(exclude_unset=True) == {"workload": None}


@pytest.mark.parametrize("payload", [{"connected": 12}, {"mood": 3}])
def test_draft_answers_still_reject_out_of_range_values_and_unknown_questions(payload):
    with pytest.raises(ValidationError):
        DraftAnswers.model_validate(payload)
