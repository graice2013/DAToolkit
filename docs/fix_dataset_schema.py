"""
数据集模型定义文件生成脚本

本脚本用于生成 DataMind 项目的数据集相关 Pydantic 模型定义文件。
主要功能是将数据集的数据模型（Schema）代码写入到指定路径的文件中。
这些模型用于 FastAPI 的请求/响应数据验证和序列化。

使用场景：
- 初始化或修复数据集模型定义文件
- 确保数据集相关的 Pydantic 模型定义符合项目规范

作者：DataMind Team
"""

import os

# 切换工作目录到后端项目根目录
# 这样可以使用相对路径来访问项目文件
os.chdir('e:/dev/trae_projects/DAToolkit/backend')

# 数据集模型的 Python 代码字符串
# 包含数据集创建、更新、响应等 Pydantic 模型定义
dataset_schema = '''"""
数据集模型定义模块 (Dataset Schemas)

本模块定义了与数据集相关的所有 Pydantic 数据模型，
用于 FastAPI 的请求参数验证和响应数据序列化。

主要模型：
- DatasetCreate: 创建数据集请求模型
- DatasetUpdate: 更新数据集请求模型  
- DatasetResponse: 数据集响应模型
- DatasetListResponse: 数据集列表响应模型
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List, Any


class DatasetCreate(BaseModel):
    """
    数据集创建请求模型
    
    用于验证创建新数据集时的请求数据。
    
    属性:
        name (str): 数据集名称，必填
        project_id (str): 所属项目ID，必填
        description (Optional[str]): 数据集描述，可选，默认为None
    """
    name: str  # 数据集名称
    project_id: str  # 所属项目ID
    description: Optional[str] = None  # 数据集描述，可选


class DatasetUpdate(BaseModel):
    """
    数据集更新请求模型
    
    用于验证更新现有数据集时的请求数据。
    所有字段均为可选，允许部分更新。
    
    属性:
        name (Optional[str]): 新的数据集名称，可选
        description (Optional[str]): 新的数据集描述，可选
    """
    name: Optional[str] = None  # 数据集名称，可选
    description: Optional[str] = None  # 数据集描述，可选


class DatasetResponse(BaseModel):
    """
    数据集响应模型
    
    用于序列化返回给客户端的数据集详细信息。
    包含数据集的完整元数据和状态信息。
    
    属性:
        id (str): 数据集唯一标识符
        name (str): 数据集名称
        description (Optional[str]): 数据集描述
        project_id (str): 所属项目ID
        file_path (Optional[str]): 文件存储路径
        file_type (Optional[str]): 文件类型（如 csv, xlsx 等）
        file_size (Optional[int]): 文件大小（字节）
        row_count (Optional[int]): 数据行数
        column_count (Optional[int]): 数据列数
        column_info (Optional[Any]): 列信息（如列名、数据类型等）
        status (str): 数据集状态
        created_at (datetime): 创建时间
    """
    # 配置模型以支持从 ORM 对象创建
    model_config = ConfigDict(from_attributes=True)

    id: str  # 数据集唯一标识符
    name: str  # 数据集名称
    description: Optional[str]  # 数据集描述
    project_id: str  # 所属项目ID
    file_path: Optional[str]  # 文件存储路径
    file_type: Optional[str]  # 文件类型
    file_size: Optional[int]  # 文件大小（字节）
    row_count: Optional[int]  # 数据行数
    column_count: Optional[int]  # 数据列数
    column_info: Optional[Any]  # 列信息（JSON格式）
    status: str  # 数据集状态（如 active, processing, error 等）
    created_at: datetime  # 创建时间


class DatasetListResponse(BaseModel):
    """
    数据集列表响应模型
    
    用于返回分页的数据集列表。
    
    属性:
        items (List[DatasetResponse]): 数据集对象列表
        total (int): 总记录数（用于分页）
    """
    items: List[DatasetResponse]  # 数据集列表
    total: int  # 总记录数
'''

# 将模型定义写入到指定文件
# 使用 utf-8 编码以支持中文字符
with open('app/schemas/dataset.py', 'w', encoding='utf-8') as f:
    f.write(dataset_schema)

# 输出成功信息
print('app/schemas/dataset.py fixed!')
