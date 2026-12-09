from pydantic import BaseModel, ConfigDict

from app.schemas.numbers import OneDecimalNumber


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
