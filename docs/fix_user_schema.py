"""
用户模式修复脚本

本脚本用于修复 backend/app/schemas/user.py 文件中的 Pydantic 模式定义。
主要功能是将 UserResponse 类中的 model_config 配置更新为使用 ConfigDict，
以兼容 Pydantic v2 的语法规范。

使用方法:
    直接运行: python fix_user_schema.py

注意:
    - 脚本会修改 backend/app/schemas/user.py 文件
    - 运行前请确保已备份重要数据
"""

import os

# 切换工作目录到后端项目根目录
# 这是为了确保文件操作路径的正确性
os.chdir('e:/dev/trae_projects/DAToolkit/backend')

# 定义用户模式文件的内容
# 包含用户相关的 Pydantic 模型定义
user_schema = '''"""
User Schemas
用户数据模式定义模块

本模块定义了用户相关的 Pydantic 模型，用于数据验证和序列化。
包括用户创建、更新和响应等场景的数据结构。
"""

from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime
from typing import Optional


class UserCreate(BaseModel):
    """
    用户创建请求模型
    
    用于处理用户注册时的数据验证。
    
    Attributes:
        username: 用户名，必填，唯一标识
        email: 邮箱地址，必填，需符合邮箱格式
        password: 密码，必填
        full_name: 全名，可选，默认为 None
    """
    username: str
    email: EmailStr
    password: str
    full_name: Optional[str] = None


class UserUpdate(BaseModel):
    """
    用户信息更新请求模型
    
    用于处理用户更新个人信息时的数据验证。
    所有字段均为可选，用户可以选择性更新。
    
    Attributes:
        email: 新邮箱地址，可选
        full_name: 新全名，可选
    """
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None


class UserResponse(BaseModel):
    """
    用户响应模型
    
    用于API响应中返回用户信息的序列化。
    包含用户的完整信息（不包括敏感信息如密码）。
    
    Attributes:
        id: 用户唯一标识符
        username: 用户名
        email: 邮箱地址
        full_name: 全名
        role: 用户角色
        is_active: 账户是否激活
        created_at: 账户创建时间
        updated_at: 最后更新时间
    """
    # Pydantic v2 配置：启用从 ORM 模型属性读取数据
    # from_attributes=True 允许从 SQLAlchemy 等 ORM 对象自动转换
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

# 将定义好的模式内容写入文件
# 使用 utf-8 编码以支持中文内容
with open('app/schemas/user.py', 'w', encoding='utf-8') as f:
    f.write(user_schema)

# 输出完成提示信息
print('app/schemas/user.py fixed!')
