from sqlalchemy.orm import Session

from app.models import Organization


class OrganizationRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, organization_id: int) -> Organization:
        return self.db.get_one(Organization, organization_id)
