from dataclasses import dataclass
from typing import NoReturn

from app.domain.checkins import Answers, CheckinStatus
from app.domain.errors import AlreadySubmitted, NotFound
from app.models import Checkin, User
from app.repositories.checkin_repository import CheckinRepository


@dataclass(frozen=True)
class EmployeeCheckins:
    draft: Checkin | None
    submitted: list[Checkin]


class CheckinService:
    """What an employee can do with their own check-ins. Nobody can reach another person's check-in."""

    def __init__(self, checkins: CheckinRepository):
        self.checkins = checkins

    def list_mine(self, employee: User) -> EmployeeCheckins:
        all_checkins = self.checkins.list_for_user(employee.id)
        return EmployeeCheckins(
            draft=next((c for c in all_checkins if c.status == CheckinStatus.DRAFT), None),
            submitted=[c for c in all_checkins if c.status == CheckinStatus.SUBMITTED],
        )

    def get_mine(self, employee: User, checkin_id: int) -> Checkin:
        checkin = self.checkins.find_for_user(employee.id, checkin_id)
        if checkin is None:
            raise NotFound("Check-in not found")
        return checkin

    def start(self, employee: User) -> tuple[Checkin, bool]:
        """Returns the open draft, creating it if needed, and whether it was just created."""
        was_created = self.checkins.create_draft_unless_one_exists(employee.id)
        draft = self.checkins.find_draft(employee.id)
        assert draft is not None
        return draft, was_created

    def save_draft(self, employee: User, checkin_id: int, answers: dict[str, int | None]) -> Checkin:
        """Saves any of the three answers. Questions left out keep their saved value."""
        saved = self.checkins.save_draft_answers(employee.id, checkin_id, answers)
        if saved is None:
            self._explain_why_it_cannot_change(employee, checkin_id)
        return saved

    def submit(self, employee: User, checkin_id: int, answers: Answers) -> Checkin:
        """Stores the final answers with the score calculated here, never by the client."""
        submitted = self.checkins.submit_draft(employee.id, checkin_id, answers, answers.score())
        if submitted is None:
            self._explain_why_it_cannot_change(employee, checkin_id)
        return submitted

    def _explain_why_it_cannot_change(self, employee: User, checkin_id: int) -> NoReturn:
        self.get_mine(employee, checkin_id)  # raises NotFound when it isn't theirs
        raise AlreadySubmitted("This check-in has already been submitted")
