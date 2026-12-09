from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domain.roles import Role
from app.models import User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def find_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def find_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(func.lower(User.email) == email.strip().lower()))

    def count_employees(self, organization_id: int, team_id: int | None = None) -> int:
        query = select(func.count()).select_from(User).where(
            User.organization_id == organization_id,
            User.role == Role.EMPLOYEE,
        )
        if team_id is not None:
            query = query.where(User.team_id == team_id)
        return self.db.scalar(query) or 0
