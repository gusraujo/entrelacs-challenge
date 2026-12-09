"""Builds services for each request and works out who is signed in."""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import open_session
from app.domain.hr_report import ReportingMonth
from app.domain.roles import Role
from app.models import User
from app.repositories.checkin_repository import CheckinRepository
from app.repositories.organization_repository import OrganizationRepository
from app.repositories.team_repository import TeamRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.checkin_service import CheckinService
from app.services.hr_report_service import HrReportService

DatabaseSession = Annotated[Session, Depends(open_session)]


def get_auth_service(db: DatabaseSession) -> AuthService:
    return AuthService(UserRepository(db), OrganizationRepository(db), TeamRepository(db))


def get_checkin_service(db: DatabaseSession) -> CheckinService:
    return CheckinService(CheckinRepository(db))


def get_hr_report_service(db: DatabaseSession) -> HrReportService:
    return HrReportService(
        UserRepository(db),
        TeamRepository(db),
        OrganizationRepository(db),
        CheckinRepository(db),
        ReportingMonth.parse(get_settings().reporting_month),
    )


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
CheckinServiceDep = Annotated[CheckinService, Depends(get_checkin_service)]
HrReportServiceDep = Annotated[HrReportService, Depends(get_hr_report_service)]

_bearer_token = HTTPBearer(auto_error=False)


def get_current_user(
    auth: AuthServiceDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_token)],
) -> User:
    """The signed-in user is loaded from the database, so role and organization never come from the request."""
    user = auth.user_from_token(credentials.credentials) if credentials else None
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not signed in",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def _require(role: Role):
    def check_role(user: Annotated[User, Depends(get_current_user)]) -> User:
        if user.role != role:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed for your role")
        return user

    return check_role


CurrentUser = Annotated[User, Depends(get_current_user)]
CurrentEmployee = Annotated[User, Depends(_require(Role.EMPLOYEE))]
CurrentHrUser = Annotated[User, Depends(_require(Role.HR))]
