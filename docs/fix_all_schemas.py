import os

os.chdir('e:/dev/trae_projects/DAToolkit/backend')

# Fix project schema
project_schema = '''"""
Project Schemas
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List


class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


class ProjectResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    description: Optional[str]
    user_id: str
    created_at: datetime
    updated_at: Optional[datetime] = None


class ProjectListResponse(BaseModel):
    items: List[ProjectResponse]
    total: int
'''

with open('app/schemas/project.py', 'w', encoding='utf-8') as f:
    f.write(project_schema)
print('app/schemas/project.py fixed!')

# Fix dataset schema
dataset_schema = '''"""
Dataset Schemas
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List, Any


class DatasetCreate(BaseModel):
    name: str
    project_id: str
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
'''

with open('app/schemas/dataset.py', 'w', encoding='utf-8') as f:
    f.write(dataset_schema)
print('app/schemas/dataset.py fixed!')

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


class MessageCreate(BaseModel):
    content: str
    conversation_id: Optional[str] = None
    project_id: Optional[str] = None


class ConversationCreate(BaseModel):
    title: Optional[str] = None
    project_id: Optional[str] = None


class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    content: str
    role: str
    conversation_id: str
    created_at: datetime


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

print('All schemas fixed!')