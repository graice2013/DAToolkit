"""
Report Schemas
"""

from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Dict


class ReportRequest(BaseModel):
    analysis_id: str
    format: str = "csv"


class ReportResponse(BaseModel):
    success: bool = True
    message: Optional[str] = None
    data: Optional[Dict] = None
