from __future__ import annotations

from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field


class RecordCreate(BaseModel):
	project_name: str = Field(..., min_length=1)
	registry: str = Field(..., min_length=1)
	vintage: int = Field(..., ge=0)
	quantity: int = Field(..., ge=0)
	serial_number: Optional[str] = None


class EventOut(BaseModel):
	id: int
	event_type: str
	created_at: datetime

	class Config:
		from_attributes = True


class RecordOut(BaseModel):
	id: str
	project_name: str
	registry: str
	vintage: int
	quantity: int
	serial_number: Optional[str]
	created_at: datetime
	events: List[EventOut]

	class Config:
		from_attributes = True



