from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, PlainSerializer, StrictInt, StrictStr

from app.domain.checkins import CheckinStatus
from app.domain.roles import Role

# StrictInt refuses "7", 7.5 and true: only whole JSON numbers from 0 to 10 are answers.
Answer = Annotated[StrictInt, Field(ge=0, le=10)]

# Decimals are kept exact internally and sent to the browser as plain numbers like 71.3.
OneDecimalNumber = Annotated[Decimal, PlainSerializer(float, return_type=float)]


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


class DraftAnswers(BaseModel):
    model_config = ConfigDict(extra="forbid")

    connected: Answer | None = None
    supported: Answer | None = None
    workload: Answer | None = None


class FinalAnswers(BaseModel):
    model_config = ConfigDict(extra="forbid")

    connected: Answer
    supported: Answer
    workload: Answer


class CheckinResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: CheckinStatus
    connected: int | None
    supported: int | None
    workload: int | None
    score: OneDecimalNumber | None
    updated_at: datetime
    submitted_at: datetime | None


class MyCheckins(BaseModel):
    draft: CheckinResponse | None
    submitted: list[CheckinResponse]


class TeamResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class WellbeingOverview(BaseModel):
    """Aggregates only. Never add individual answers, scores or employee identifiers here."""

    reporting_month: str
    organization_name: str
    team: TeamResponse | None
    eligible_employees: int
    respondents: int
    participation_percent: OneDecimalNumber | None
    average_score: OneDecimalNumber | None
    average_withheld: bool
    minimum_respondents: int
