from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Numeric, SmallInteger, String, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Checkin(Base):
    __tablename__ = "checkins"
    __table_args__ = (
        CheckConstraint("status IN ('draft', 'submitted')", name="ck_checkins_status_is_known"),
        CheckConstraint("connected BETWEEN 0 AND 10", name="ck_checkins_connected_0_to_10"),
        CheckConstraint("supported BETWEEN 0 AND 10", name="ck_checkins_supported_0_to_10"),
        CheckConstraint("workload BETWEEN 0 AND 10", name="ck_checkins_workload_0_to_10"),
        CheckConstraint(
            "(status = 'draft' AND score IS NULL AND submitted_at IS NULL)"
            " OR (status = 'submitted' AND connected IS NOT NULL AND supported IS NOT NULL"
            " AND workload IS NOT NULL AND score IS NOT NULL AND submitted_at IS NOT NULL)",
            name="ck_checkins_submitted_ones_are_complete",
        ),
        Index("uq_checkins_one_draft_per_user", "user_id", unique=True, postgresql_where=text("status = 'draft'")),
        Index("ix_checkins_user_submitted_at", "user_id", "submitted_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    status: Mapped[str] = mapped_column(String(16))  # a CheckinStatus value
    connected: Mapped[int | None] = mapped_column(SmallInteger)
    supported: Mapped[int | None] = mapped_column(SmallInteger)
    workload: Mapped[int | None] = mapped_column(SmallInteger)
    score: Mapped[Decimal | None] = mapped_column(Numeric(4, 1))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
