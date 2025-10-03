from __future__ import annotations

from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker, Session


DATABASE_URL = "sqlite:///./carbon_ledger.db"

# echo=False to keep logs clean; set to True for debugging
engine = create_engine(
	DATABASE_URL,
	connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False, class_=Session)

Base = declarative_base()


def get_session() -> Generator[Session, None, None]:
	"""FastAPI dependency that yields a SQLAlchemy session and ensures cleanup."""
	session = SessionLocal()
	try:
		yield session
	finally:
		session.close()



