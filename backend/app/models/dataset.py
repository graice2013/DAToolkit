"""
Dataset Model
"""

from sqlalchemy import Column, String, ForeignKey, Integer, JSON, DateTime
from sqlalchemy.sql import func
from app.database import Base
import uuid


class Dataset(Base):
    __tablename__ = "datasets"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    description = Column(String)
    project_id = Column(String, ForeignKey("projects.id"))
    file_path = Column(String)
    file_type = Column(String)
    file_size = Column(Integer)
    row_count = Column(Integer)
    column_count = Column(Integer)
    column_info = Column(JSON)
    status = Column(String, default="pending")
    error_message = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
