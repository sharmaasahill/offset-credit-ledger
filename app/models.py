from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Enum, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship, Mapped, mapped_column

from .database import Base


class Record(Base):
	__tablename__ = "records"

	# Deterministic business ID (primary key)
	id: Mapped[str] = mapped_column(String(64), primary_key=True, index=True)

	project_name: Mapped[str] = mapped_column(String(255), nullable=False)
	registry: Mapped[str] = mapped_column(String(64), nullable=False)
	vintage: Mapped[int] = mapped_column(Integer, nullable=False)
	quantity: Mapped[int] = mapped_column(Integer, nullable=False)
	serial_number: Mapped[str | None] = mapped_column(String(128), nullable=True)
	created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

	events: Mapped[list[Event]] = relationship("Event", back_populates="record", cascade="all, delete-orphan")


class Event(Base):
	__tablename__ = "events"

	id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
	record_id: Mapped[str] = mapped_column(String(64), ForeignKey("records.id", ondelete="CASCADE"), index=True, nullable=False)
	event_type: Mapped[str] = mapped_column(String(16), nullable=False)  # CREATED | RETIRED
	created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

	# Trick to enforce single RETIRED event per record in SQLite:
	# This column is set to record_id for RETIRED events and NULL otherwise.
	# UNIQUE constraint allows many NULLs but only one non-NULL per record.
	retire_unique: Mapped[str | None] = mapped_column(String(64), nullable=True)

	record: Mapped[Record] = relationship("Record", back_populates="events")

	__table_args__ = (
		UniqueConstraint("retire_unique", name="uq_events_retire_once"),
	)



