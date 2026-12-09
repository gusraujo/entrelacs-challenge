from fastapi import APIRouter, Response, status

from app.dependencies import CheckinServiceDep, CurrentEmployee
from app.domain.checkins import Answers
from app.schemas.checkins import CheckinResponse, DraftAnswers, FinalAnswers, MyCheckins

router = APIRouter(prefix="/api/checkins", tags=["checkins"])


@router.get("")
def list_my_checkins(employee: CurrentEmployee, checkins: CheckinServiceDep) -> MyCheckins:
    return MyCheckins.model_validate(checkins.list_mine(employee), from_attributes=True)


@router.post("", status_code=status.HTTP_201_CREATED)
def start_checkin(employee: CurrentEmployee, checkins: CheckinServiceDep, response: Response) -> CheckinResponse:
    draft, was_created = checkins.start(employee)
    if not was_created:
        response.status_code = status.HTTP_200_OK
    return CheckinResponse.model_validate(draft)


@router.get("/{checkin_id}")
def get_my_checkin(checkin_id: int, employee: CurrentEmployee, checkins: CheckinServiceDep) -> CheckinResponse:
    return CheckinResponse.model_validate(checkins.get_mine(employee, checkin_id))


@router.patch("/{checkin_id}")
def save_draft(
    checkin_id: int, answers: DraftAnswers, employee: CurrentEmployee, checkins: CheckinServiceDep
) -> CheckinResponse:
    saved = checkins.save_draft(employee, checkin_id, answers.model_dump(exclude_unset=True))
    return CheckinResponse.model_validate(saved)


@router.post("/{checkin_id}/submit")
def submit_checkin(
    checkin_id: int, answers: FinalAnswers, employee: CurrentEmployee, checkins: CheckinServiceDep
) -> CheckinResponse:
    submitted = checkins.submit(employee, checkin_id, Answers(**answers.model_dump()))
    return CheckinResponse.model_validate(submitted)
