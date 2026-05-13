"""
数据分析任务数据模式（Analysis Schemas）
========================================

本模块定义了数据分析任务相关的 Pydantic 数据模型，用于分析任务的创建、更新
以及 API 响应中的分析任务数据序列化。

包含的模型：
- AnalysisCreate: 分析任务创建时的请求模型
- AnalysisUpdate: 分析任务信息更新时的请求模型
- AnalysisResponse: 分析任务信息的响应模型（用于 API 返回）
- AnalysisListResponse: 分析任务列表的响应模型（包含分页信息）
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List, Any


class AnalysisCreate(BaseModel):
    """
    分析任务创建模型

    用于创建新分析任务时的请求参数验证。

    Attributes:
        name: 分析任务名称，必填
        analysis_type: 分析类型（如 descriptive、correlation、regression 等），必填
        project_id: 分析任务所属项目的 ID，必填
        dataset_id: 关联的数据集 ID，可选（某些分析可能不需要数据集）
        config: 分析任务的配置参数（如选择的列、参数设置等），可选，通常为字典结构
    """

    name: str  # 分析任务名称
    analysis_type: str  # 分析类型（描述性统计/相关性分析/回归分析等）
    project_id: str  # 所属项目 ID
    dataset_id: Optional[str] = None  # 关联数据集 ID，可选
    config: Optional[dict] = None  # 分析配置参数（如选择的列、参数等）


class AnalysisUpdate(BaseModel):
    """
    分析任务更新模型

    用于更新分析任务信息时的请求参数验证。
    所有字段均为可选，只需提供需要修改的字段。

    Attributes:
        name: 新的分析任务名称，可选
        config: 新的分析配置参数，可选
    """

    name: Optional[str] = None  # 新分析任务名称
    config: Optional[dict] = None  # 新分析配置参数


class AnalysisResponse(BaseModel):
    """
    分析任务响应模型

    用于 API 返回分析任务信息时的数据序列化。
    配置了 from_attributes=True 以支持从 ORM 模型直接转换。
    包含分析任务的基本信息、配置、执行结果和状态。

    Attributes:
        id: 分析任务唯一标识（UUID 格式）
        name: 分析任务名称
        analysis_type: 分析类型
        project_id: 分析任务所属项目的 ID
        dataset_id: 关联的数据集 ID
        config: 分析任务的配置参数（JSON 结构）
        result: 分析任务的执行结果（JSON 结构，包含统计指标、图表数据等）
        status: 分析任务的状态（如 pending、running、completed、failed 等）
        created_at: 分析任务创建时间
        executed_at: 分析任务实际执行完成的时间
    """

    model_config = ConfigDict(from_attributes=True)  # 允许从 ORM 对象创建

    id: str  # 分析任务唯一标识
    name: str  # 分析任务名称
    analysis_type: str  # 分析类型
    project_id: str  # 所属项目 ID
    dataset_id: Optional[str]  # 关联数据集 ID
    config: Optional[Any]  # 分析配置参数（JSON）
    result: Optional[Any]  # 分析结果数据（JSON）
    status: str  # 任务状态（pending/running/completed/failed）
    created_at: datetime  # 创建时间
    executed_at: Optional[datetime] = None  # 执行完成时间


class AnalysisListResponse(BaseModel):
    """
    分析任务列表响应模型

    用于 API 返回分析任务列表时的数据序列化，包含分页信息。

    Attributes:
        items: 分析任务响应对象的列表
        total: 符合条件的分析任务总数（用于前端分页计算）
    """

    items: List[AnalysisResponse]  # 分析任务列表
    total: int  # 分析任务总数
