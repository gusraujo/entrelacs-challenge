from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StrictInt

from app.domain.checkins import CheckinStatus
from app.schemas.numbers import OneDecimalNumber

# StrictInt refuses "7", 7.5 and true: only whole JSON numbers from 0 to 10 are answers.
Answer = Annotated[StrictInt, Field(ge=0, le=10)]


class DraftAnswers(BaseModel):
    """Any of the three answers. Questions left out keep their saved value."""

    model_config = ConfigDict(extra="forbid")

    connected: Answer | None = None
    supported: Answer | None = None
    workload: Answer | None = None


class FinalAnswers(BaseModel):
    """All three answers are required to submit. There is no score field: the server calculates it."""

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
