from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Team


class TeamRepository:
    def __init__(self, db: Session):
        self.db = db

    def find(self, team_id: int) -> Team | None:
        return self.db.get(Team, team_id)

    def find_in_organization(self, organization_id: int, team_id: int) -> Team | None:
        return self.db.scalar(select(Team).where(Team.id == team_id, Team.organization_id == organization_id))

    def list_for_organization(self, organization_id: int) -> list[Team]:
        return list(self.db.scalars(select(Team).where(Team.organization_id == organization_id).order_by(Team.name)))
