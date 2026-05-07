"""
Analysis Model
"""

from sqlalchemy import Column, String, ForeignKey, JSON, Integer, Float, DateTime
from sqlalchemy.sql import func
from app.database import Base
import uuid


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    project_id = Column(String, ForeignKey("projects.id"))
    dataset_id = Column(String, ForeignKey("datasets.id"))
    analysis_type = Column(String, nullable=False)
    config = Column(JSON)
    result = Column(JSON)
    summary = Column(String)
    status = Column(String, default="pending")
    progress = Column(Integer, default=0)
    execution_time = Column(Float)
    error_message = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
