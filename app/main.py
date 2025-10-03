from __future__ import annotations

from fastapi import FastAPI, HTTPException, Depends, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .database import Base, engine, get_session
from . import models, schemas, id_utils


app = FastAPI(title="Offset Carbon Credit Ledger", version="0.1.0")


@app.on_event("startup")
def on_startup() -> None:
	# Create tables if not present (simple prototype)
	Base.metadata.create_all(bind=engine)


@app.post("/records", response_model=schemas.RecordOut, status_code=status.HTTP_201_CREATED)
def create_record(payload: schemas.RecordCreate, session: Session = Depends(get_session)) -> schemas.RecordOut:
	generated_id = id_utils.generate_record_id(
		project_name=payload.project_name,
		registry=payload.registry,
		vintage=payload.vintage,
		quantity=payload.quantity,
	)

	existing = session.get(models.Record, generated_id)
	if existing is not None:
		# Idempotent create: return existing (200 OK)
		# But FastAPI decorator declares 201; override here
		from fastapi.responses import JSONResponse
		return JSONResponse(
			status_code=status.HTTP_200_OK,
			content=_serialize_record(existing),
		)

	record = models.Record(
		id=generated_id,
		project_name=payload.project_name,
		registry=payload.registry,
		vintage=payload.vintage,
		quantity=payload.quantity,
		serial_number=payload.serial_number,
	)
	session.add(record)
	session.flush()  # ensure PK available

	created_event = models.Event(record_id=record.id, event_type="CREATED", retire_unique=None)
	session.add(created_event)
	session.commit()
	session.refresh(record)

	return _record_to_schema(record)


@app.post("/records/{record_id}/retire", response_model=schemas.RecordOut)
def retire_record(record_id: str, session: Session = Depends(get_session)) -> schemas.RecordOut:
	record = session.get(models.Record, record_id)
	if record is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")

	retire_event = models.Event(record_id=record.id, event_type="RETIRED", retire_unique=record.id)
	session.add(retire_event)
	try:
		session.commit()
	except IntegrityError:
		session.rollback()
		raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Record already retired")

	session.refresh(record)
	return _record_to_schema(record)


@app.get("/records/{record_id}", response_model=schemas.RecordOut)
def get_record(record_id: str, session: Session = Depends(get_session)) -> schemas.RecordOut:
	record = session.get(models.Record, record_id)
	if record is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found")
	return _record_to_schema(record)


def _record_to_schema(record: models.Record) -> schemas.RecordOut:
	# Ensure events are loaded and ordered by created_at ascending
	events = sorted(record.events, key=lambda e: e.created_at)
	return schemas.RecordOut(
		id=record.id,
		project_name=record.project_name,
		registry=record.registry,
		vintage=record.vintage,
		quantity=record.quantity,
		serial_number=record.serial_number,
		created_at=record.created_at,
		events=[schemas.EventOut.model_validate(e) for e in events],
	)


def _serialize_record(record: models.Record) -> dict:
	return _record_to_schema(record).model_dump(mode="json")




