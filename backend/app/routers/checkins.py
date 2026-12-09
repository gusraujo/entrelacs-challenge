from fastapi import APIRouter, Response, status

from app.dependencies import CurrentEmployee, DatabaseSession
from app.schemas import CheckinResponse, DraftAnswers, FinalAnswers, MyCheckins
from app.services import checkins

router = APIRouter(prefix="/api/checkins", tags=["checkins"])


@router.get("")
def list_my_checkins(employee: CurrentEmployee, db: DatabaseSession) -> MyCheckins:
    draft, submitted = checkins.list_own_checkins(db, employee)
    return MyCheckins(
        draft=CheckinResponse.model_validate(draft) if draft else None,
        submitted=[CheckinResponse.model_validate(c) for c in submitted],
    )


@router.post("", status_code=status.HTTP_201_CREATED)
def start_checkin(employee: CurrentEmployee, db: DatabaseSession, response: Response) -> CheckinResponse:
    draft, was_created = checkins.start_checkin(db, employee)
    if not was_created:
        response.status_code = status.HTTP_200_OK
    return CheckinResponse.model_validate(draft)


@router.get("/{checkin_id}")
def get_my_checkin(checkin_id: int, employee: CurrentEmployee, db: DatabaseSession) -> CheckinResponse:
    return CheckinResponse.model_validate(checkins.find_own_checkin(db, employee, checkin_id))


@router.patch("/{checkin_id}")
def save_draft(
    checkin_id: int, answers: DraftAnswers, employee: CurrentEmployee, db: DatabaseSession
) -> CheckinResponse:
    saved = checkins.save_draft(db, employee, checkin_id, answers.model_dump(exclude_unset=True))
    return CheckinResponse.model_validate(saved)


@router.post("/{checkin_id}/submit")
def submit_checkin(
    checkin_id: int, answers: FinalAnswers, employee: CurrentEmployee, db: DatabaseSession
) -> CheckinResponse:
    submitted = checkins.submit_checkin(db, employee, checkin_id, **answers.model_dump())
    return CheckinResponse.model_validate(submitted)
