import os

os.chdir('e:/dev/trae_projects/DAToolkit/backend')

user_schema = '''"""
User Schemas
"""

from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime
from typing import Optional


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    username: str
    email: EmailStr
    full_name: Optional[str]
    role: str
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
'''

with open('app/schemas/user.py', 'w', encoding='utf-8') as f:
    f.write(user_schema)

print('app/schemas/user.py fixed!')