"""Integration tests run the real API against a real Postgres database whose name ends in _test."""

from collections.abc import Callable
from datetime import datetime
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import make_url, text

from app.config import get_settings
from app.database import SessionFactory, engine
from app.main import app
from app.domain.checkins import CheckinStatus
from app.domain.roles import Role
from app.models import Checkin, Organization, Team, User
from app.domain.checkins import Answers
from app.security import hash_password
from app.seed import DEMO_PASSWORD, seed

BACKEND_FOLDER = Path(__file__).resolve().parents[2]

SignIn = Callable[[str], dict[str, str]]


@pytest.fixture(scope="session", autouse=True)
def migrated_test_database():
    database_name = make_url(get_settings().database_url).database or ""
    if not database_name.endswith("_test"):
        pytest.exit(f"Integration tests need a database ending in _test, got '{database_name}'.", returncode=2)

    alembic_config = Config(str(BACKEND_FOLDER / "alembic.ini"))
    alembic_config.set_main_option("script_location", str(BACKEND_FOLDER / "alembic"))
    command.upgrade(alembic_config, "head")
    yield
    engine.dispose()


@pytest.fixture(autouse=True)
def empty_tables_after_each_test():
    yield
    with engine.begin() as connection:
        connection.execute(text("TRUNCATE checkins, users, teams, organizations RESTART IDENTITY CASCADE"))


@pytest.fixture
def db():
    with SessionFactory() as session:
        yield session


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sign_in(client) -> SignIn:
    """Signs in with the demo password and returns the Authorization header."""

    def _sign_in(email: str) -> dict[str, str]:
        response = client.post("/api/auth/login", json={"email": email, "password": DEMO_PASSWORD})
        assert response.status_code == 200, response.text
        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    return _sign_in


@pytest.fixture
def seeded(db):
    seed(db)


class ScenarioBuilder:
    """Creates small, explicit data sets so each aggregation test shows exactly what it depends on."""

    def __init__(self, db):
        self.db = db
        self._password_hash = hash_password(DEMO_PASSWORD)
        self._people_created = 0

    def organization(self, name: str) -> Organization:
        return self._save(Organization(name=name))

    def team(self, organization: Organization, name: str) -> Team:
        return self._save(Team(organization_id=organization.id, name=name))

    def employee(self, organization: Organization, team: Team) -> User:
        return self._person(organization, team, Role.EMPLOYEE)

    def hr_user(self, organization: Organization) -> User:
        return self._person(organization, None, Role.HR)

    def submitted_checkin(self, employee: User, at: datetime, answers: tuple[int, int, int]) -> Checkin:
        connected, supported, workload = answers
        return self._save(
            Checkin(
                user_id=employee.id,
                status=CheckinStatus.SUBMITTED,
                connected=connected,
                supported=supported,
                workload=workload,
                score=Answers(connected, supported, workload).score(),
                created_at=at,
                updated_at=at,
                submitted_at=at,
            )
        )

    def draft_checkin(self, employee: User, answers: tuple[int | None, int | None, int | None]) -> Checkin:
        connected, supported, workload = answers
        return self._save(
            Checkin(
                user_id=employee.id,
                status=CheckinStatus.DRAFT,
                connected=connected,
                supported=supported,
                workload=workload,
            )
        )

    def save(self) -> None:
        self.db.commit()

    def _person(self, organization: Organization, team: Team | None, role: Role) -> User:
        self._people_created += 1
        number = self._people_created
        return self._save(
            User(
                email=f"person{number}@scenario.example",
                full_name=f"Person {number}",
                password_hash=self._password_hash,
                role=role,
                organization_id=organization.id,
                team_id=team.id if team else None,
            )
        )

    def _save(self, record):
        self.db.add(record)
        self.db.flush()
        return record


@pytest.fixture
def scenario(db) -> ScenarioBuilder:
    return ScenarioBuilder(db)
