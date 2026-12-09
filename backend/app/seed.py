"""Synthetic demonstration data. Every name, email and answer is fictional.

Reporting month: November 2026. Expected dashboard values (see README):

Lumen Works      eligible 14, respondents 8, participation 57.1%, average 71.3 (71.25 rounded half-up)
  Engineering    eligible 7,  respondents 6, participation 85.7%, average 73.3
  Design         eligible 4,  respondents 2, participation 50.0%, average withheld
  Operations     eligible 3,  respondents 0, participation 0.0%,  average withheld
  Research       eligible 0,  "No eligible employees"
Harbor & Pine    eligible 8,  respondents 6, participation 75.0%, average 67.2
  Sales          eligible 5,  respondents 5, participation 100.0%, average 70.7 (exactly at the threshold)
  Support        eligible 3,  respondents 1, participation 33.3%, average withheld
"""

import argparse
from dataclasses import dataclass
from datetime import UTC, datetime

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.database import SessionFactory
from app.domain.checkins import CheckinStatus
from app.domain.roles import Role
from app.models import Checkin, Organization, Team, User
from app.domain.checkins import Answers
from app.security import hash_password

# Local demonstration credential shared by every seeded account. Not used anywhere else.
DEMO_PASSWORD = "wellbeing-demo"

RawAnswers = tuple[int | None, int | None, int | None]


@dataclass(frozen=True)
class Entry:
    kind: CheckinStatus
    at: datetime
    answers: RawAnswers


def submitted(month: int, day: int, answers: tuple[int, int, int]) -> Entry:
    return Entry(CheckinStatus.SUBMITTED, datetime(2026, month, day, 10, tzinfo=UTC), answers)


def draft(month: int, day: int, answers: RawAnswers) -> Entry:
    return Entry(CheckinStatus.DRAFT, datetime(2026, month, day, 10, tzinfo=UTC), answers)


ORGANIZATIONS: dict[str, dict] = {
    "Lumen Works": {
        "domain": "lumen.example",
        "hr": "Helena Ward",
        "teams": {
            "Engineering": {
                # Three submissions: October is outside the month, then two in November; the later one counts.
                "Ana Silva": [submitted(10, 1, (6, 5, 4)), submitted(11, 3, (4, 3, 5)), submitted(11, 20, (8, 7, 9))],
                # A draft newer than the submission must not replace it.
                "Bruno Costa": [submitted(11, 5, (7, 6, 8)), draft(11, 28, (5, None, None))],
                # The December submission is after the month and must not replace November's.
                "Carla Mendes": [submitted(11, 7, (9, 8, 7)), submitted(12, 2, (3, 3, 3))],
                "Diego Rocha": [submitted(11, 10, (6, 7, 5))],
                "Elena Duarte": [submitted(11, 12, (5, 6, 6))],
                "Felipe Nunes": [submitted(11, 15, (10, 9, 9))],
                "Gabriel Lima": [draft(11, 18, (7, 7, None))],
            },
            "Design": {
                "Hugo Martins": [submitted(11, 4, (5, 4, 6)), submitted(11, 25, (6, 5, 7))],
                "Iris Campos": [submitted(11, 9, (7, 8, 6))],
                "Joao Pereira": [submitted(10, 20, (8, 8, 8))],
                "Karen Alves": [],
            },
            "Operations": {
                "Lucas Ferreira": [draft(11, 14, (4, 5, None))],
                "Marta Gomes": [],
                "Nina Barros": [],
            },
            "Research": {},
        },
    },
    "Harbor & Pine": {
        "domain": "harbor.example",
        "hr": "Hannah Price",
        "teams": {
            "Sales": {
                "Olivia Reed": [submitted(11, 2, (3, 4, 5)), submitted(11, 22, (5, 6, 7))],
                "Pedro Santos": [submitted(11, 6, (8, 9, 7))],
                "Quinn Taylor": [submitted(11, 11, (6, 6, 6))],
                "Rafael Moura": [submitted(11, 16, (7, 5, 6))],
                "Sofia Lopes": [submitted(11, 26, (9, 9, 10))],
            },
            "Support": {
                "Tomas Ribeiro": [submitted(11, 8, (4, 6, 5))],
                # A fully answered draft is still a draft.
                "Ursula King": [draft(11, 19, (8, 8, 8))],
                "Victor Hale": [],
            },
        },
    },
}


def email_for(full_name: str, domain: str) -> str:
    return f"{full_name.split()[0].lower()}@{domain}"


def seed(db: Session) -> None:
    password_hash = hash_password(DEMO_PASSWORD)

    for org_name, spec in ORGANIZATIONS.items():
        organization = Organization(name=org_name)
        db.add(organization)
        db.flush()

        db.add(
            User(
                email=f"hr@{spec['domain']}",
                full_name=spec["hr"],
                password_hash=password_hash,
                role=Role.HR,
                organization_id=organization.id,
            )
        )

        for team_name, members in spec["teams"].items():
            team = Team(name=team_name, organization_id=organization.id)
            db.add(team)
            db.flush()

            for full_name, entries in members.items():
                user = User(
                    email=email_for(full_name, spec["domain"]),
                    full_name=full_name,
                    password_hash=password_hash,
                    role=Role.EMPLOYEE,
                    organization_id=organization.id,
                    team_id=team.id,
                )
                db.add(user)
                db.flush()

                for entry in entries:
                    connected, supported, workload = entry.answers
                    is_submitted = entry.kind == CheckinStatus.SUBMITTED
                    db.add(
                        Checkin(
                            user_id=user.id,
                            status=entry.kind,
                            connected=connected,
                            supported=supported,
                            workload=workload,
                            score=Answers(connected, supported, workload).score() if is_submitted else None,  # type: ignore[arg-type]
                            created_at=entry.at,
                            updated_at=entry.at,
                            submitted_at=entry.at if is_submitted else None,
                        )
                    )
    db.commit()


def reset(db: Session) -> None:
    db.execute(text("TRUNCATE checkins, users, teams, organizations RESTART IDENTITY CASCADE"))
    db.commit()


def main() -> None:
    parser = argparse.ArgumentParser(description="Load synthetic demonstration data.")
    parser.add_argument("--reset", action="store_true", help="delete all data first")
    args = parser.parse_args()

    with SessionFactory() as db:
        if args.reset:
            reset(db)
        elif db.scalar(select(func.count()).select_from(Organization)):
            print("Seed skipped: data already present (use --reset to reload).")
            return
        seed(db)
        print("Seed loaded.")


if __name__ == "__main__":
    main()
