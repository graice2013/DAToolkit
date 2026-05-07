import os

os.chdir('e:/dev/trae_projects/DAToolkit/backend')

# Fix analysis schema
analysis_schema = '''"""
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
'''

with open('app/schemas/analysis.py', 'w', encoding='utf-8') as f:
    f.write(analysis_schema)
print('app/schemas/analysis.py fixed!')

# Fix chat schema
chat_schema = '''"""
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
'''

with open('app/schemas/chat.py', 'w', encoding='utf-8') as f:
    f.write(chat_schema)
print('app/schemas/chat.py fixed!')

# Fix auth schema
auth_schema = '''"""
Auth Schemas
"""

from pydantic import BaseModel
from typing import Optional


class LoginRequest(BaseModel):
    username: str
    password: str


class RefreshTokenRequest(BaseModel):
    refresh_token: str
'''

with open('app/schemas/auth.py', 'w', encoding='utf-8') as f:
    f.write(auth_schema)
print('app/schemas/auth.py fixed!')

# Fix common schema
common_schema = '''"""
Common Schemas
"""

from pydantic import BaseModel
from typing import Optional, Any


class SuccessResponse(BaseModel):
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None
'''

with open('app/schemas/common.py', 'w', encoding='utf-8') as f:
    f.write(common_schema)
print('app/schemas/common.py fixed!')

print('All schemas fixed!')