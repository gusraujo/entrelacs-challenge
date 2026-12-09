from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import open_session
from app.domain.roles import Role
from app.models import User
from app.security import user_id_from_token

DatabaseSession = Annotated[Session, Depends(open_session)]

_bearer_token = HTTPBearer(auto_error=False)


def get_current_user(
    db: DatabaseSession,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_token)],
) -> User:
    """The signed-in user is loaded from the database, so role and organization never come from the request."""
    user_id = user_id_from_token(credentials.credentials) if credentials else None
    user = db.get(User, user_id) if user_id is not None else None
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
