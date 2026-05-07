"""
Database Setup and Session Management
"""

from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

# Database Engine
if "sqlite" in settings.database_url:
    engine = create_engine(
        settings.database_url,
        connect_args={"check_same_thread": False},
    )
else:
    engine = create_engine(
        settings.database_url,
        pool_pre_ping=True,
        pool_size=10,
        max_overflow=20,
    )

# Session Local
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base Model
Base = declarative_base()


def get_db() -> Generator:
    """Dependency to get a database session"""
    try:
        db = SessionLocal()
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Initialize database - create all tables"""
    from app import models
    Base.metadata.create_all(bind=engine)
