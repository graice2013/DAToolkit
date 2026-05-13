"""
模块说明：DataMind 项目 Pydantic 模型修复脚本

本脚本用于修复 DataMind 项目后端的所有 Pydantic Schema 文件。
主要功能包括：
1. 生成并写入 Analysis（分析）相关的 Pydantic 模型定义
2. 生成并写入 Chat（聊天）相关的 Pydantic 模型定义
3. 生成并写入 Auth（认证）相关的 Pydantic 模型定义
4. 生成并写入 Common（通用）相关的 Pydantic 模型定义

这些 Schema 用于 API 请求/响应的数据验证和序列化。

使用方法：
    python fix_all_schemas_v2.py

注意：
    - 本脚本会直接覆盖 backend/app/schemas/ 目录下的所有 schema 文件
    - 执行前请确保已备份重要数据
"""

import os

# 切换工作目录到后端项目根目录
# 确保后续文件操作路径正确
os.chdir('e:/dev/trae_projects/DAToolkit/backend')

# ==================== Analysis Schema（分析模块）====================
# 定义分析相关的 Pydantic 模型，用于数据验证和序列化
analysis_schema = '''"""
Analysis Schemas
分析模块数据模型定义

本模块定义了与分析(Analysis)相关的所有 Pydantic 模型，
用于 API 请求参数验证和响应数据序列化。
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List, Any


class AnalysisCreate(BaseModel):
    """
    分析创建请求模型
    
    用于创建新的分析任务时的请求参数验证。
    
    属性:
        name: 分析任务名称，必填
        analysis_type: 分析类型（如：trend, correlation, forecast等），必填
        project_id: 所属项目ID，必填
        dataset_id: 关联的数据集ID，可选
        config: 分析配置参数（JSON格式），可选
    """
    name: str
    analysis_type: str
    project_id: str
    dataset_id: Optional[str] = None
    config: Optional[dict] = None


class AnalysisUpdate(BaseModel):
    """
    分析更新请求模型
    
    用于更新现有分析任务时的请求参数验证。
    所有字段均为可选，只更新提供的字段。
    
    属性:
        name: 新的分析任务名称，可选
        config: 新的分析配置参数，可选
    """
    name: Optional[str] = None
    config: Optional[dict] = None


class AnalysisResponse(BaseModel):
    """
    分析响应模型
    
    用于 API 返回分析任务详情时的数据序列化。
    
    属性:
        id: 分析任务唯一标识符
        name: 分析任务名称
        analysis_type: 分析类型
        project_id: 所属项目ID
        dataset_id: 关联的数据集ID
        config: 分析配置参数
        result: 分析结果数据
        status: 分析任务状态（如：pending, running, completed, failed）
        created_at: 创建时间
        executed_at: 执行完成时间，可选
    """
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
    """
    分析列表响应模型
    
    用于 API 返回分析任务列表时的数据序列化。
    
    属性:
        items: 分析任务列表
        total: 总记录数，用于分页
    """
    items: List[AnalysisResponse]
    total: int
'''

# 将 Analysis Schema 写入文件
with open('app/schemas/analysis.py', 'w', encoding='utf-8') as f:
    f.write(analysis_schema)
print('app/schemas/analysis.py fixed!')

# ==================== Chat Schema（聊天模块）====================
# 定义聊天相关的 Pydantic 模型
chat_schema = '''"""
Chat Schemas
聊天模块数据模型定义

本模块定义了与聊天(Chat)相关的所有 Pydantic 模型，
包括消息、会话等实体的请求和响应模型。
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List, Any


class ChatMessageCreate(BaseModel):
    """
    聊天消息创建请求模型
    
    用于发送新消息时的请求参数验证。
    
    属性:
        content: 消息内容，必填
        conversation_id: 所属会话ID，可选（新会话时为空）
        project_id: 关联的项目ID，可选
    """
    content: str
    conversation_id: Optional[str] = None
    project_id: Optional[str] = None


class ChatMessageResponse(BaseModel):
    """
    聊天消息响应模型
    
    用于 API 返回消息详情时的数据序列化。
    
    属性:
        id: 消息唯一标识符
        content: 消息内容
        role: 消息角色（user/assistant）
        conversation_id: 所属会话ID
        created_at: 创建时间
    """
    model_config = ConfigDict(from_attributes=True)

    id: str
    content: str
    role: str
    conversation_id: str
    created_at: datetime


class ConversationCreate(BaseModel):
    """
    会话创建请求模型
    
    用于创建新会话时的请求参数验证。
    
    属性:
        title: 会话标题，可选（默认为空）
        project_id: 关联的项目ID，可选
    """
    title: Optional[str] = None
    project_id: Optional[str] = None


class ConversationResponse(BaseModel):
    """
    会话响应模型
    
    用于 API 返回会话详情时的数据序列化。
    
    属性:
        id: 会话唯一标识符
        title: 会话标题
        project_id: 关联的项目ID
        created_at: 创建时间
    """
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: Optional[str]
    project_id: Optional[str]
    created_at: datetime


class ConversationListResponse(BaseModel):
    """
    会话列表响应模型
    
    用于 API 返回会话列表时的数据序列化。
    
    属性:
        items: 会话列表
        total: 总记录数，用于分页
    """
    items: List[ConversationResponse]
    total: int
'''

# 将 Chat Schema 写入文件
with open('app/schemas/chat.py', 'w', encoding='utf-8') as f:
    f.write(chat_schema)
print('app/schemas/chat.py fixed!')

# ==================== Auth Schema（认证模块）====================
# 定义认证相关的 Pydantic 模型
auth_schema = '''"""
Auth Schemas
认证模块数据模型定义

本模块定义了与用户认证(Authentication)相关的 Pydantic 模型，
包括登录、Token 刷新等操作的请求参数验证。
"""

from pydantic import BaseModel
from typing import Optional


class LoginRequest(BaseModel):
    """
    用户登录请求模型
    
    用于用户登录时的请求参数验证。
    
    属性:
        username: 用户名，必填
        password: 密码，必填
    """
    username: str
    password: str


class RefreshTokenRequest(BaseModel):
    """
    Token 刷新请求模型
    
    用于刷新访问令牌时的请求参数验证。
    
    属性:
        refresh_token: 刷新令牌，必填
    """
    refresh_token: str
'''

# 将 Auth Schema 写入文件
with open('app/schemas/auth.py', 'w', encoding='utf-8') as f:
    f.write(auth_schema)
print('app/schemas/auth.py fixed!')

# ==================== Common Schema（通用模块）====================
# 定义通用的 Pydantic 模型
common_schema = '''"""
Common Schemas
通用数据模型定义

本模块定义了项目中通用的 Pydantic 模型，
可在多个模块中复用。
"""

from pydantic import BaseModel
from typing import Optional, Any


class SuccessResponse(BaseModel):
    """
    通用成功响应模型
    
    用于 API 返回成功状态时的标准响应格式。
    
    属性:
        success: 操作是否成功，默认为 True
        message: 操作结果消息，可选
        data: 响应数据，可为任意类型，可选
    """
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None
'''

# 将 Common Schema 写入文件
with open('app/schemas/common.py', 'w', encoding='utf-8') as f:
    f.write(common_schema)
print('app/schemas/common.py fixed!')

# 脚本执行完成提示
print('All schemas fixed!')
