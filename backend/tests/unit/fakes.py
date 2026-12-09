"""In-memory stand-ins for the repositories, so services can be tested without a database."""

from datetime import UTC, datetime
from decimal import Decimal

from app.domain.checkins import Answers, CheckinStatus
from app.domain.hr_report import ReportingMonth
from app.models import Checkin, Organization, Team, User


class InMemoryUsers:
    def __init__(self, *users: User):
        self.users = list(users)

    def find_by_id(self, user_id: int) -> User | None:
        return next((u for u in self.users if u.id == user_id), None)

    def find_by_email(self, email: str) -> User | None:
        return next((u for u in self.users if u.email == email.strip().lower()), None)

    def count_employees(self, organization_id: int, team_id: int | None = None) -> int:
        return sum(
            1
            for u in self.users
            if u.organization_id == organization_id and u.role == "employee" and team_id in (None, u.team_id)
        )


class InMemoryOrganizations:
    def __init__(self, *organizations: Organization):
        self.organizations = {o.id: o for o in organizations}

    def get(self, organization_id: int) -> Organization:
        return self.organizations[organization_id]


class InMemoryTeams:
    def __init__(self, *teams: Team):
        self.teams = list(teams)

    def find(self, team_id: int) -> Team | None:
        return next((t for t in self.teams if t.id == team_id), None)

    def find_in_organization(self, organization_id: int, team_id: int) -> Team | None:
        team = self.find(team_id)
        return team if team and team.organization_id == organization_id else None

    def list_for_organization(self, organization_id: int) -> list[Team]:
        return [t for t in self.teams if t.organization_id == organization_id]


class InMemoryCheckins:
    def __init__(self, scores_by_scope: dict | None = None):
        self.rows: list[Checkin] = []
        self.scores_by_scope = scores_by_scope or {}
        self.months_asked: list[ReportingMonth] = []

    def find_for_user(self, user_id: int, checkin_id: int) -> Checkin | None:
        return next((c for c in self.rows if c.id == checkin_id and c.user_id == user_id), None)

    def find_draft(self, user_id: int) -> Checkin | None:
        return next((c for c in self.rows if c.user_id == user_id and c.status == CheckinStatus.DRAFT), None)

    def list_for_user(self, user_id: int) -> list[Checkin]:
        return [c for c in self.rows if c.user_id == user_id]

    def create_draft_unless_one_exists(self, user_id: int) -> bool:
        if self.find_draft(user_id):
            return False
        self.rows.append(Checkin(id=len(self.rows) + 1, user_id=user_id, status=CheckinStatus.DRAFT))
        return True

    def save_draft_answers(self, user_id: int, checkin_id: int, answers: dict[str, int | None]) -> Checkin | None:
        draft = self._open_draft(user_id, checkin_id)
        if draft:
            for question, value in answers.items():
                setattr(draft, question, value)
        return draft

    def submit_draft(self, user_id: int, checkin_id: int, answers: Answers, score: Decimal) -> Checkin | None:
        draft = self._open_draft(user_id, checkin_id)
        if draft:
            draft.connected, draft.supported, draft.workload = answers.connected, answers.supported, answers.workload
            draft.score, draft.status, draft.submitted_at = score, CheckinStatus.SUBMITTED, datetime.now(UTC)
        return draft

    def latest_scores_in_month(self, organization_id: int, team_id: int | None, month: ReportingMonth) -> list[Decimal]:
        self.months_asked.append(month)
        return self.scores_by_scope.get((organization_id, team_id), [])

    def _open_draft(self, user_id: int, checkin_id: int) -> Checkin | None:
        checkin = self.find_for_user(user_id, checkin_id)
        return checkin if checkin and checkin.status == CheckinStatus.DRAFT else None
