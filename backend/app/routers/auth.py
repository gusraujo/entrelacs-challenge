from fastapi import APIRouter, HTTPException, status
from sqlalchemy import func, select

from app.dependencies import CurrentUser, DatabaseSession
from app.models import Organization, Team, User
from app.schemas import AccessToken, Profile, SignInRequest
from app.security import create_access_token, password_matches

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login")
def sign_in(request: SignInRequest, db: DatabaseSession) -> AccessToken:
    user = db.scalar(select(User).where(func.lower(User.email) == request.email.strip().lower()))
    is_valid = password_matches(request.password, user.password_hash if user else None)
    if user is None or not is_valid:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    return AccessToken(access_token=create_access_token(user.id))


@router.get("/me")
def my_profile(user: CurrentUser, db: DatabaseSession) -> Profile:
    organization = db.get_one(Organization, user.organization_id)
    team = db.get(Team, user.team_id) if user.team_id is not None else None
    return Profile(
        full_name=user.full_name,
        email=user.email,
        role=user.role,
        organization_name=organization.name,
        team_name=team.name if team else None,
    )
