from decimal import Decimal

from sqlalchemy import func, select, text, update
from sqlalchemy.dialects.postgresql import distinct_on, insert
from sqlalchemy.orm import Session

from app.domain.checkins import Answers, CheckinStatus
from app.domain.hr_report import ReportingMonth
from app.domain.roles import Role
from app.models import Checkin, User


class CheckinRepository:
    def __init__(self, db: Session):
        self.db = db

    def find_for_user(self, user_id: int, checkin_id: int) -> Checkin | None:
        return self.db.scalar(select(Checkin).where(Checkin.id == checkin_id, Checkin.user_id == user_id))

    def find_draft(self, user_id: int) -> Checkin | None:
        return self.db.scalar(select(Checkin).where(Checkin.user_id == user_id, Checkin.status == CheckinStatus.DRAFT))

    def list_for_user(self, user_id: int) -> list[Checkin]:
        """The open draft first, then submitted check-ins from newest to oldest."""
        query = (
            select(Checkin)
            .where(Checkin.user_id == user_id)
            .order_by(Checkin.submitted_at.desc().nulls_first(), Checkin.id.desc())
        )
        return list(self.db.scalars(query))

    def create_draft_unless_one_exists(self, user_id: int) -> bool:
        """Returns True when a new draft was created. The database allows only one draft per user."""
        created_id = self.db.scalar(
            insert(Checkin)
            .values(user_id=user_id, status=CheckinStatus.DRAFT)
            .on_conflict_do_nothing(index_elements=["user_id"], index_where=text("status = 'draft'"))
            .returning(Checkin.id)
        )
        self.db.commit()
        return created_id is not None

    def save_draft_answers(self, user_id: int, checkin_id: int, answers: dict[str, int | None]) -> Checkin | None:
        """Returns None when the check-in is not an open draft of this user."""
        return self._update_draft(user_id, checkin_id, **answers)

    def submit_draft(self, user_id: int, checkin_id: int, answers: Answers, score: Decimal) -> Checkin | None:
        """Returns None when the check-in is not an open draft of this user."""
        return self._update_draft(
            user_id,
            checkin_id,
            connected=answers.connected,
            supported=answers.supported,
            workload=answers.workload,
            score=score,
            status=CheckinStatus.SUBMITTED,
            submitted_at=func.now(),
        )

    def latest_scores_in_month(self, organization_id: int, team_id: int | None, month: ReportingMonth) -> list[Decimal]:
        """One score per employee: their most recent submission inside the month. Drafts are never included."""
        query = (
            select(Checkin.score)
            .join(User, User.id == Checkin.user_id)
            .where(
                User.organization_id == organization_id,
                User.role == Role.EMPLOYEE,
                Checkin.status == CheckinStatus.SUBMITTED,
                Checkin.submitted_at >= month.starts_at,
                Checkin.submitted_at < month.ends_at,
            )
            .ext(distinct_on(Checkin.user_id))
            .order_by(Checkin.user_id, Checkin.submitted_at.desc(), Checkin.id.desc())
        )
        if team_id is not None:
            query = query.where(User.team_id == team_id)
        return [score for score in self.db.scalars(query) if score is not None]

    def _update_draft(self, user_id: int, checkin_id: int, **values) -> Checkin | None:
        # The status check is part of the UPDATE itself, so two simultaneous submits cannot both succeed.
        checkin = self.db.scalar(
            update(Checkin)
            .where(Checkin.id == checkin_id, Checkin.user_id == user_id, Checkin.status == CheckinStatus.DRAFT)
            .values(**values, updated_at=func.now())
            .returning(Checkin)
        )
        self.db.commit()
        return checkin
