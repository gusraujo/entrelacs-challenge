from dataclasses import dataclass

from app.domain.errors import InvalidCredentials
from app.models import User
from app.repositories.organization_repository import OrganizationRepository
from app.repositories.team_repository import TeamRepository
from app.repositories.user_repository import UserRepository
from app.security import create_access_token, password_matches, user_id_from_token


@dataclass(frozen=True)
class UserProfile:
    full_name: str
    email: str
    role: str
    organization_name: str
    team_name: str | None


class AuthService:
    def __init__(self, users: UserRepository, organizations: OrganizationRepository, teams: TeamRepository):
        self.users = users
        self.organizations = organizations
        self.teams = teams

    def sign_in(self, email: str, password: str) -> str:
        """Returns an access token, or raises InvalidCredentials."""
        user = self.users.find_by_email(email)
        # Always check a password, even for an unknown email, so both cases take the same time.
        is_valid = password_matches(password, user.password_hash if user else None)
        if user is None or not is_valid:
            raise InvalidCredentials("Invalid email or password")
        return create_access_token(user.id)

    def user_from_token(self, token: str) -> User | None:
        user_id = user_id_from_token(token)
        return self.users.find_by_id(user_id) if user_id is not None else None

    def profile(self, user: User) -> UserProfile:
        team = self.teams.find(user.team_id) if user.team_id is not None else None
        return UserProfile(
            full_name=user.full_name,
            email=user.email,
            role=user.role,
            organization_name=self.organizations.get(user.organization_id).name,
            team_name=team.name if team else None,
        )
