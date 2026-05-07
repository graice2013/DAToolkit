"""
Analysis Schemas
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List, Any


class AnalysisCreate(BaseModel):
    name: str
    analysis_type: str
    project_id: str
    dataset_id: Optional[str] = None
    config: Optional[dict] = None


class AnalysisUpdate(BaseModel):
    name: Optional[str] = None
    config: Optional[dict] = None


class AnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    analysis_type: str
    project_id: str
    dataset_id: Optional[str]
    config: Optional[Any]
    result: Optional[Any]
    status: str
    created_at: datetime
    executed_at: Optional[datetime] = None


class AnalysisListResponse(BaseModel):
    items: List[AnalysisResponse]
    total: int
