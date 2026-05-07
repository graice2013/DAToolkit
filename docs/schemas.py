"""
Pydantic Schemas for Request/Response Validation
"""

from pydantic import BaseModel, EmailStr, Field, Optional
from typing import Optional, List, Dict, Any
from datetime import datetime


class UserBase(BaseModel):
    """Base user schema"""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr


class UserCreate(UserBase):
    """User creation schema"""
    password: str = Field(..., min_length=6)
    full_name: Optional[str] = None


class UserUpdate(BaseModel):
    """User update schema"""
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None


class UserResponse(UserBase):
    """User response schema"""
    id: str
    full_name: Optional[str]
    avatar_url: Optional[str]
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """Token response schema"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    """Login request schema"""
    username: str
    password: str


class ProjectBase(BaseModel):
    """Base project schema"""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    visibility: str = "private"
    tags: List[str] = []
    settings: Dict[str, Any] = {}


class ProjectCreate(ProjectBase):
    """Project creation schema"""
    pass


class ProjectUpdate(BaseModel):
    """Project update schema"""
    name: Optional[str] = None
    description: Optional[str] = None
    visibility: Optional[str] = None
    tags: Optional[List[str]] = None
    settings: Optional[Dict[str, Any]] = None


class ProjectResponse(ProjectBase):
    """Project response schema"""
    id: str
    user_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DatasetBase(BaseModel):
    """Base dataset schema"""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None


class DatasetCreate(DatasetBase):
    """Dataset creation schema"""
    project_id: str


class ColumnInfo(BaseModel):
    """Column information schema"""
    name: str
    type: str
    nullable: bool
    sample: Optional[Any] = None


class DatasetResponse(DatasetBase):
    """Dataset response schema"""
    id: str
    project_id: str
    file_path: str
    file_type: str
    file_size: Optional[int]
    row_count: Optional[int]
    column_count: Optional[int]
    column_info: Optional[List[ColumnInfo]]
    preview_data: Optional[List[Dict]]
    status: str
    error_message: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class AnalysisBase(BaseModel):
    """Base analysis schema"""
    name: Optional[str] = None
    analysis_type: str = Field(..., description="trend|comparison|distribution|correlation|regression|clustering")
    config: Dict[str, Any] = {}


class AnalysisCreate(AnalysisBase):
    """Analysis creation schema"""
    project_id: str
    dataset_id: Optional[str] = None


class AnalysisResponse(AnalysisBase):
    """Analysis response schema"""
    id: str
    project_id: str
    dataset_id: Optional[str]
    result: Optional[Dict]
    summary: Optional[str]
    status: str
    progress: int
    error_message: Optional[str]
    execution_time: Optional[float]
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class ReportBase(BaseModel):
    """Base report schema"""
    title: str = Field(..., min_length=1, max_length=300)
    template: Optional[str] = "standard"
    format: str = "docx"


class ReportCreate(ReportBase):
    """Report creation schema"""
    project_id: str
    analysis_id: Optional[str] = None
    content: Optional[Dict] = None


class ReportResponse(ReportBase):
    """Report response schema"""
    id: str
    project_id: str
    analysis_id: Optional[str]
    content: Optional[Dict]
    file_path: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ChatMessageBase(BaseModel):
    """Base chat message schema"""
    content: str


class ChatMessageCreate(ChatMessageBase):
    """Chat message creation schema"""
    conversation_id: Optional[str] = None
    project_id: Optional[str] = None
    dataset_ids: List[str] = []
    context: Dict[str, Any] = {}


class ChatMessageResponse(BaseModel):
    """Chat message response schema"""
    conversation_id: str
    message_id: str
    content: str
    actions: Optional[List[Dict]] = []
    data_references: Optional[List[Dict]] = []


class ConversationResponse(BaseModel):
    """Conversation response schema"""
    id: str
    project_id: Optional[str]
    user_id: str
    title: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ChartConfig(BaseModel):
    """Chart configuration schema"""
    chart_type: str = Field(..., description="bar|line|pie|scatter|radar|gauge|funnel|treemap")
    x_axis: Optional[str] = None
    y_axis: Optional[str] = None
    series: List[Dict[str, Any]] = []
    options: Dict[str, Any] = {}


class PaginatedResponse(BaseModel):
    """Paginated response schema"""
    items: List[Any]
    total: int
    page: int
    page_size: int
    pages: int


class SuccessResponse(BaseModel):
    """Success response schema"""
    success: bool = True
    message: str = "操作成功"
    data: Optional[Any] = None


class ErrorResponse(BaseModel):
    """Error response schema"""
    success: bool = False
    error: Dict[str, str]
