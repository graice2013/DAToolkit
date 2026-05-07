"""
Chat Schemas
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List, Any


class ChatMessageCreate(BaseModel):
    content: str
    conversation_id: Optional[str] = None
    project_id: Optional[str] = None


class ChatMessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    content: str
    role: str
    conversation_id: str
    created_at: datetime


class ConversationCreate(BaseModel):
    title: Optional[str] = None
    project_id: Optional[str] = None


class ConversationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: Optional[str]
    project_id: Optional[str]
    created_at: datetime


class ConversationListResponse(BaseModel):
    items: List[ConversationResponse]
    total: int
