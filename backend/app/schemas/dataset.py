"""
Dataset Schemas
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List, Any


class DatasetCreate(BaseModel):
    name: str
    project_id: str
    description: Optional[str] = None


class DatasetUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class DatasetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    description: Optional[str]
    project_id: str
    file_path: Optional[str]
    file_type: Optional[str]
    file_size: Optional[int]
    row_count: Optional[int]
    column_count: Optional[int]
    column_info: Optional[Any]
    status: str
    created_at: datetime


class DatasetListResponse(BaseModel):
    items: List[DatasetResponse]
    total: int
