import enum
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Numeric,
    SmallInteger,
    String,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Role(enum.StrEnum):
    employee = "employee"
    hr = "hr"


class CheckinStatus(enum.StrEnum):
    draft = "draft"
    submitted = "submitted"


def _text_enum(enum_class: type[enum.Enum], name: str) -> Enum:
    """Stores the enum as plain text guarded by a CHECK constraint, which is simpler to migrate than a Postgres ENUM."""
    return Enum(
        enum_class,
        name=name,
        native_enum=False,
        create_constraint=True,
        length=16,
        values_callable=lambda members: [member.value for member in members],
    )


class Organization(Base):
    __tablename__ = "organizations"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True)


class Team(Base):
    __tablename__ = "teams"
    __table_args__ = (
        UniqueConstraint("organization_id", "name"),
        # Lets users reference (team, organization) together, see User below.
        UniqueConstraint("id", "organization_id", name="uq_teams_id_organization"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), index=True)
    name: Mapped[str] = mapped_column(String(120))


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        # An employee's team must belong to the employee's own organization.
        ForeignKeyConstraint(
            ["team_id", "organization_id"],
            ["teams.id", "teams.organization_id"],
            name="fk_users_team_in_same_organization",
        ),
        CheckConstraint(
            "(role = 'hr' AND team_id IS NULL) OR (role = 'employee' AND team_id IS NOT NULL)",
            name="ck_users_only_employees_have_a_team",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    full_name: Mapped[str] = mapped_column(String(120))
    password_hash: Mapped[str] = mapped_column(String(100))
    role: Mapped[Role] = mapped_column(_text_enum(Role, "user_role"))
    organization_id: Mapped[int] = mapped_column(ForeignKey("organizations.id"), index=True)
    team_id: Mapped[int | None] = mapped_column(index=True)


class Checkin(Base):
    __tablename__ = "checkins"
    __table_args__ = (
        CheckConstraint("connected BETWEEN 0 AND 10", name="ck_checkins_connected_0_to_10"),
        CheckConstraint("supported BETWEEN 0 AND 10", name="ck_checkins_supported_0_to_10"),
        CheckConstraint("workload BETWEEN 0 AND 10", name="ck_checkins_workload_0_to_10"),
        CheckConstraint(
            "(status = 'draft' AND score IS NULL AND submitted_at IS NULL)"
            " OR (status = 'submitted' AND connected IS NOT NULL AND supported IS NOT NULL"
            " AND workload IS NOT NULL AND score IS NOT NULL AND submitted_at IS NOT NULL)",
            name="ck_checkins_submitted_ones_are_complete",
        ),
        Index(
            "uq_checkins_one_draft_per_user",
            "user_id",
            unique=True,
            postgresql_where=text("status = 'draft'"),
        ),
        Index("ix_checkins_user_submitted_at", "user_id", "submitted_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    status: Mapped[CheckinStatus] = mapped_column(_text_enum(CheckinStatus, "checkin_status"))
    connected: Mapped[int | None] = mapped_column(SmallInteger)
    supported: Mapped[int | None] = mapped_column(SmallInteger)
    workload: Mapped[int | None] = mapped_column(SmallInteger)
    score: Mapped[Decimal | None] = mapped_column(Numeric(4, 1))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
