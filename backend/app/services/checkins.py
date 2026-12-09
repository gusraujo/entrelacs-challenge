"""Check-in rules for employees. Every function only ever touches the given employee's own check-ins."""

from sqlalchemy import func, select, text, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.domain.errors import AlreadySubmitted, NotFound
from app.domain.checkins import CheckinStatus
from app.models import Checkin, User
from app.domain.checkins import Answers


def find_own_checkin(db: Session, employee: User, checkin_id: int) -> Checkin:
    checkin = db.scalar(select(Checkin).where(Checkin.id == checkin_id, Checkin.user_id == employee.id))
    if checkin is None:
        raise NotFound("Check-in not found")
    return checkin


def list_own_checkins(db: Session, employee: User) -> tuple[Checkin | None, list[Checkin]]:
    """Returns the open draft (if any) and the submitted check-ins, newest first."""
    checkins = db.scalars(
        select(Checkin)
        .where(Checkin.user_id == employee.id)
        .order_by(Checkin.submitted_at.desc().nulls_first(), Checkin.id.desc())
    ).all()
    draft = next((c for c in checkins if c.status == CheckinStatus.DRAFT), None)
    submitted = [c for c in checkins if c.status == CheckinStatus.SUBMITTED]
    return draft, submitted


def start_checkin(db: Session, employee: User) -> tuple[Checkin, bool]:
    """Opens a draft, or returns the one already open. Returns (draft, was_created).

    Safe to call twice at the same moment: the database allows only one draft per employee.
    """
    created_id = db.scalar(
        insert(Checkin)
        .values(user_id=employee.id, status=CheckinStatus.DRAFT)
        .on_conflict_do_nothing(index_elements=["user_id"], index_where=text("status = 'draft'"))
        .returning(Checkin.id)
    )
    db.commit()
    draft = db.scalar(select(Checkin).where(Checkin.user_id == employee.id, Checkin.status == CheckinStatus.DRAFT))
    assert draft is not None
    return draft, created_id is not None


def save_draft(db: Session, employee: User, checkin_id: int, answers: dict[str, int | None]) -> Checkin:
    """Saves any subset of the answers. Unanswered questions stay empty."""
    return _update_own_draft(db, employee, checkin_id, **answers)


def submit_checkin(
    db: Session, employee: User, checkin_id: int, *, connected: int, supported: int, workload: int
) -> Checkin:
    """Stores the final answers and the server-calculated score in one step."""
    return _update_own_draft(
        db,
        employee,
        checkin_id,
        connected=connected,
        supported=supported,
        workload=workload,
        score=Answers(connected, supported, workload).score(),
        status=CheckinStatus.SUBMITTED,
        submitted_at=func.now(),
    )


def _update_own_draft(db: Session, employee: User, checkin_id: int, **values) -> Checkin:
    # The status check is part of the UPDATE itself, so two simultaneous submits cannot both succeed.
    checkin = db.scalar(
        update(Checkin)
        .where(Checkin.id == checkin_id, Checkin.user_id == employee.id, Checkin.status == CheckinStatus.DRAFT)
        .values(**values, updated_at=func.now())
        .returning(Checkin)
    )
    db.commit()
    if checkin is None:
        find_own_checkin(db, employee, checkin_id)  # raises NotFound if it isn't theirs
        raise AlreadySubmitted("This check-in has already been submitted")
    return checkin
