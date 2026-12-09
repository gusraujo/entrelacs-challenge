import pytest

from app.domain.errors import InvalidCredentials
from app.models import Organization, Team, User
from app.security import hash_password, user_id_from_token
from app.services.auth_service import AuthService
from tests.unit.fakes import InMemoryOrganizations, InMemoryTeams, InMemoryUsers

PASSWORD = "correct horse"
ANA = User(
    id=1,
    email="ana@lumen.example",
    full_name="Ana Silva",
    password_hash=hash_password(PASSWORD),
    role="employee",
    organization_id=1,
    team_id=10,
)


@pytest.fixture
def service() -> AuthService:
    return AuthService(
        InMemoryUsers(ANA),
        InMemoryOrganizations(Organization(id=1, name="Lumen Works")),
        InMemoryTeams(Team(id=10, organization_id=1, name="Engineering")),
    )


def test_signing_in_returns_a_token_for_that_user(service):
    token = service.sign_in("  ANA@lumen.example ", PASSWORD)
    assert user_id_from_token(token) == ANA.id
    assert service.user_from_token(token) is ANA


@pytest.mark.parametrize(("email", "password"), [("ana@lumen.example", "wrong"), ("nobody@lumen.example", PASSWORD)])
def test_wrong_password_and_unknown_email_fail_the_same_way(service, email, password):
    with pytest.raises(InvalidCredentials, match="Invalid email or password"):
        service.sign_in(email, password)


def test_profile_names_the_organization_and_team(service):
    profile = service.profile(ANA)
    assert (profile.organization_name, profile.team_name, profile.role) == ("Lumen Works", "Engineering", "employee")
