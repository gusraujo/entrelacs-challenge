from fastapi import APIRouter

from app.dependencies import AuthServiceDep, CurrentUser
from app.schemas.auth import AccessToken, Profile, SignInRequest

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login")
def sign_in(request: SignInRequest, auth: AuthServiceDep) -> AccessToken:
    return AccessToken(access_token=auth.sign_in(request.email, request.password))


@router.get("/me")
def my_profile(user: CurrentUser, auth: AuthServiceDep) -> Profile:
    return Profile.model_validate(auth.profile(user), from_attributes=True)
