"""
Schema修复脚本

本脚本用于修复DataMind项目中的Pydantic数据模型（Schema）定义文件。
主要功能包括：
1. 重新生成项目(Project)相关的数据模型定义
2. 重新生成数据集(Dataset)相关的数据模型定义
3. 重新生成分析(Analysis)相关的数据模型定义
4. 重新生成聊天(Chat)相关的数据模型定义

这些Schema定义用于API请求和响应的数据验证与序列化。

使用方法：
    python fix_all_schemas.py

注意：运行此脚本前请确保当前工作目录正确，脚本会修改backend/app/schemas/目录下的文件。
"""

import os

# 切换工作目录到backend文件夹，确保文件写入路径正确
os.chdir('e:/dev/trae_projects/DAToolkit/backend')


def write_project_schema():
    """
    写入项目(Project)相关的Pydantic模型定义。
    
    包含以下模型：
    - ProjectCreate: 创建项目时的请求模型
    - ProjectUpdate: 更新项目时的请求模型
    - ProjectResponse: 项目响应模型
    - ProjectListResponse: 项目列表响应模型
    """
    # 定义项目模块的Schema代码字符串
    project_schema = '''"""
Project Schemas
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List


class ProjectCreate(BaseModel):
    """项目创建请求模型
    
    用于接收客户端创建新项目时提交的数据。
    
    属性:
        name: 项目名称，必填字段
        description: 项目描述，可选字段，默认为None
    """
    name: str
    description: Optional[str] = None


class ProjectUpdate(BaseModel):
    """项目更新请求模型
    
    用于接收客户端更新项目信息时提交的数据。
    所有字段均为可选，允许部分更新。
    
    属性:
        name: 项目名称，可选字段
        description: 项目描述，可选字段
    """
    name: Optional[str] = None
    description: Optional[str] = None


class ProjectResponse(BaseModel):
    """项目响应模型
    
    用于API返回项目详细信息给客户端。
    配置from_attributes=True支持从ORM对象自动转换。
    
    属性:
        id: 项目唯一标识符
        name: 项目名称
        description: 项目描述
        user_id: 所属用户ID
        created_at: 创建时间
        updated_at: 最后更新时间
    """
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    description: Optional[str]
    user_id: str
    created_at: datetime
    updated_at: Optional[datetime] = None


class ProjectListResponse(BaseModel):
    """项目列表响应模型
    
    用于API返回项目列表数据，包含分页信息。
    
    属性:
        items: 项目列表，包含ProjectResponse对象
        total: 项目总数，用于分页
    """
    items: List[ProjectResponse]
    total: int
'''

    # 将Schema代码写入到指定文件
    with open('app/schemas/project.py', 'w', encoding='utf-8') as f:
        f.write(project_schema)
    print('app/schemas/project.py fixed!')


def write_dataset_schema():
    """
    写入数据集(Dataset)相关的Pydantic模型定义。
    
    包含以下模型：
    - DatasetCreate: 创建数据集时的请求模型
    - DatasetResponse: 数据集响应模型
    - DatasetListResponse: 数据集列表响应模型
    """
    # 定义数据集模块的Schema代码字符串
    dataset_schema = '''"""
Dataset Schemas
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List, Any


class DatasetCreate(BaseModel):
    """数据集创建请求模型
    
    用于接收客户端创建新数据集时提交的数据。
    
    属性:
        name: 数据集名称，必填字段
        project_id: 所属项目ID，必填字段
        description: 数据集描述，可选字段
    """
    name: str
    project_id: str
    description: Optional[str] = None


class DatasetResponse(BaseModel):
    """数据集响应模型
    
    用于API返回数据集详细信息给客户端。
    包含文件元数据和分析结果信息。
    
    属性:
        id: 数据集唯一标识符
        name: 数据集名称
        description: 数据集描述
        project_id: 所属项目ID
        file_path: 文件存储路径
        file_type: 文件类型（如csv, xlsx等）
        file_size: 文件大小（字节）
        row_count: 数据行数
        column_count: 数据列数
        column_info: 列信息（类型、名称等）
        status: 数据集状态（如processing, ready等）
        created_at: 创建时间
    """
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
    """数据集列表响应模型
    
    用于API返回数据集列表数据，包含分页信息。
    
    属性:
        items: 数据集列表，包含DatasetResponse对象
        total: 数据集总数，用于分页
    """
    items: List[DatasetResponse]
    total: int
'''

    # 将Schema代码写入到指定文件
    with open('app/schemas/dataset.py', 'w', encoding='utf-8') as f:
        f.write(dataset_schema)
    print('app/schemas/dataset.py fixed!')


def write_analysis_schema():
    """
    写入分析(Analysis)相关的Pydantic模型定义。
    
    包含以下模型：
    - AnalysisCreate: 创建分析任务时的请求模型
    - AnalysisResponse: 分析任务响应模型
    - AnalysisListResponse: 分析任务列表响应模型
    """
    # 定义分析模块的Schema代码字符串
    analysis_schema = '''"""
Analysis Schemas
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List, Any


class AnalysisCreate(BaseModel):
    """分析任务创建请求模型
    
    用于接收客户端创建新分析任务时提交的数据。
    
    属性:
        name: 分析任务名称，必填字段
        analysis_type: 分析类型（如correlation, trend等），必填字段
        project_id: 所属项目ID，必填字段
        dataset_id: 目标数据集ID，可选字段
        config: 分析配置参数，可选字段，字典类型
    """
    name: str
    analysis_type: str
    project_id: str
    dataset_id: Optional[str] = None
    config: Optional[dict] = None


class AnalysisResponse(BaseModel):
    """分析任务响应模型
    
    用于API返回分析任务详细信息给客户端。
    包含任务状态和执行结果。
    
    属性:
        id: 分析任务唯一标识符
        name: 分析任务名称
        analysis_type: 分析类型
        project_id: 所属项目ID
        dataset_id: 目标数据集ID
        config: 分析配置参数
        result: 分析结果数据
        status: 任务状态（如pending, running, completed, failed等）
        created_at: 创建时间
        executed_at: 执行完成时间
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
    """分析任务列表响应模型
    
    用于API返回分析任务列表数据，包含分页信息。
    
    属性:
        items: 分析任务列表，包含AnalysisResponse对象
        total: 分析任务总数，用于分页
    """
    items: List[AnalysisResponse]
    total: int
'''

    # 将Schema代码写入到指定文件
    with open('app/schemas/analysis.py', 'w', encoding='utf-8') as f:
        f.write(analysis_schema)
    print('app/schemas/analysis.py fixed!')


def write_chat_schema():
    """
    写入聊天(Chat)相关的Pydantic模型定义。
    
    包含以下模型：
    - MessageCreate: 创建消息时的请求模型
    - ConversationCreate: 创建会话时的请求模型
    - MessageResponse: 消息响应模型
    - ConversationResponse: 会话响应模型
    - ConversationListResponse: 会话列表响应模型
    """
    # 定义聊天模块的Schema代码字符串
    chat_schema = '''"""
Chat Schemas
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List, Any


class MessageCreate(BaseModel):
    """消息创建请求模型
    
    用于接收客户端发送新消息时提交的数据。
    
    属性:
        content: 消息内容，必填字段
        conversation_id: 所属会话ID，可选字段（新会话时为None）
        project_id: 关联项目ID，可选字段
    """
    content: str
    conversation_id: Optional[str] = None
    project_id: Optional[str] = None


class ConversationCreate(BaseModel):
    """会话创建请求模型
    
    用于接收客户端创建新会话时提交的数据。
    
    属性:
        title: 会话标题，可选字段
        project_id: 关联项目ID，可选字段
    """
    title: Optional[str] = None
    project_id: Optional[str] = None


class MessageResponse(BaseModel):
    """消息响应模型
    
    用于API返回消息详细信息给客户端。
    
    属性:
        id: 消息唯一标识符
        content: 消息内容
        role: 消息角色（如user, assistant等）
        conversation_id: 所属会话ID
        created_at: 消息创建时间
    """
    model_config = ConfigDict(from_attributes=True)

    id: str
    content: str
    role: str
    conversation_id: str
    created_at: datetime


class ConversationResponse(BaseModel):
    """会话响应模型
    
    用于API返回会话详细信息给客户端。
    
    属性:
        id: 会话唯一标识符
        title: 会话标题
        project_id: 关联项目ID
        created_at: 会话创建时间
    """
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: Optional[str]
    project_id: Optional[str]
    created_at: datetime


class ConversationListResponse(BaseModel):
    """会话列表响应模型
    
    用于API返回会话列表数据，包含分页信息。
    
    属性:
        items: 会话列表，包含ConversationResponse对象
        total: 会话总数，用于分页
    """
    items: List[ConversationResponse]
    total: int
'''

    # 将Schema代码写入到指定文件
    with open('app/schemas/chat.py', 'w', encoding='utf-8') as f:
        f.write(chat_schema)
    print('app/schemas/chat.py fixed!')


def main():
    """
    主函数，执行所有Schema文件的修复操作。
    
    按顺序修复以下模块：
    1. Project（项目）
    2. Dataset（数据集）
    3. Analysis（分析）
    4. Chat（聊天）
    
    每个模块的修复操作都会输出成功信息。
    """
    # 修复项目Schema
    write_project_schema()
    
    # 修复数据集Schema
    write_dataset_schema()
    
    # 修复分析Schema
    write_analysis_schema()
    
    # 修复聊天Schema
    write_chat_schema()
    
    # 输出全部修复完成的信息
    print('All schemas fixed!')


# 当脚本直接运行时执行main函数
if __name__ == '__main__':
    main()
