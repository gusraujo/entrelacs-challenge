from typing import Literal

from pydantic import BaseModel, Field, StrictStr

from app.domain.roles import Role


class SignInRequest(BaseModel):
    email: StrictStr = Field(max_length=254)
    password: StrictStr = Field(max_length=128)


class AccessToken(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"


class Profile(BaseModel):
    full_name: str
    email: str
    role: Role
    organization_name: str
    team_name: str | None
