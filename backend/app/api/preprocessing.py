"""
数据预处理 API（Preprocessing API）

本模块提供数据预处理相关的 REST 接口，涵盖以下功能分类：
1. 基础预处理：数据质量报告、缺失值处理、异常值检测与处理、重复值处理、
   编码转换、特征缩放、方差过滤、相关性过滤、分箱、日期特征提取
2. 数据清洗：字符串清洗、类型转换、自动类型推断、列名标准化、数据验证、
   列选择、行过滤
3. 数据转换：数学变换、列运算、透视表、宽转长、日期层级展开
4. 数据聚合：分组聚合、交叉表、时间聚合、层级汇总
5. 指标定义：派生列、条件列、时间序列指标、排名、标准化、指标模板

所有接口均以 /preprocessing 为路由前缀，且需要用户认证。
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List, Any, Union

from app.database import get_db
from app.schemas.common import SuccessResponse
from app.services.dataset_service import DatasetService
from app.services.project_service import ProjectService
from app.services.preprocessing_service import PreprocessingService
from app.services.data_preparation_service import (
    DataCleaningService, DataTransformationService,
    DataAggregationService, MetricDefinitionService, DatasetOperationService
)
from app.models.user import User
from app.api.deps import get_current_user
import pandas as pd
import os

# 创建预处理路由器，所有路由以 /preprocessing 为前缀，标签为 "Preprocessing"
router = APIRouter(prefix="/preprocessing", tags=["Preprocessing"])


def _load_dataframe(file_path: str) -> pd.DataFrame:
    """
    根据文件扩展名加载 DataFrame

    支持的文件格式：CSV、TSV、XLSX、XLS、JSON

    参数:
        file_path: str - 数据文件路径
    返回值:
        pd.DataFrame - 加载的数据框
    异常:
        - 400: 不支持的文件格式
    """
    if file_path.endswith(".csv") or file_path.endswith(".tsv"):
        return pd.read_csv(file_path)
    elif file_path.endswith(".xlsx") or file_path.endswith(".xls"):
        return pd.read_excel(file_path)
    elif file_path.endswith(".json"):
        return pd.read_json(file_path)
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format")


# ==================== 请求模型定义 ====================

class MissingValuesRequest(BaseModel):
    """缺失值处理请求参数"""
    dataset_id: str                                    # 数据集ID
    strategy: str = "drop"                             # 处理策略：drop/fill_mean/fill_median/fill_mode/fill_constant/fill_ffill/fill_bfill/fill_interpolate
    columns: Optional[List[str]] = None                # 指定处理的列（可选，默认处理所有列）
    fill_value: Optional[Any] = None                   # 填充常量值（仅 strategy=fill_constant 时使用）


class OutlierDetectRequest(BaseModel):
    """异常值检测请求参数"""
    dataset_id: str                                    # 数据集ID
    columns: Optional[List[str]] = None                # 指定检测的列（可选，默认检测所有数值列）
    method: str = "iqr"                                # 检测方法：iqr（四分位距）/ zscore（Z分数）
    factor: float = 1.5                                # 检测因子（IQR方法的倍数或Z分数的阈值）


class OutlierHandleRequest(BaseModel):
    """异常值处理请求参数"""
    dataset_id: str                                    # 数据集ID
    columns: Optional[List[str]] = None                # 指定处理的列（可选）
    method: str = "iqr"                                # 检测方法：iqr / zscore
    factor: float = 1.5                                # 检测因子
    action: str = "clip"                               # 处理方式：clip（截断）/ remove（删除）/ replace_nan（替换为NaN）


class DuplicateRequest(BaseModel):
    """重复值处理请求参数"""
    dataset_id: str                                    # 数据集ID
    subset: Optional[List[str]] = None                 # 判断重复的列子集（可选，默认使用所有列）
    action: str = "remove"                             # 处理方式：remove（删除）/ mark（标记）
    keep: str = "first"                                # 保留策略：first（保留首次出现）/ last（保留最后出现）


class EncodeRequest(BaseModel):
    """编码转换请求参数"""
    dataset_id: str                                    # 数据集ID
    columns: List[str]                                 # 需要编码的列名列表
    method: str = "onehot"                             # 编码方法：onehot（独热编码）/ label（标签编码）/ ordinal（有序编码）
    drop_first: bool = False                           # 是否删除独热编码的第一列（避免多重共线性）


class ScaleRequest(BaseModel):
    """特征缩放请求参数"""
    dataset_id: str                                    # 数据集ID
    columns: Optional[List[str]] = None                # 指定缩放的列（可选，默认处理所有数值列）
    method: str = "standard"                           # 缩放方法：standard（标准化）/ minmax（最小最大化）/ robust（鲁棒缩放）/ maxabs（最大绝对值缩放）


class VarianceFilterRequest(BaseModel):
    """方差过滤请求参数"""
    dataset_id: str                                    # 数据集ID
    threshold: float = 0.0                             # 方差阈值，低于此值的列将被过滤


class CorrelationFilterRequest(BaseModel):
    """相关性过滤请求参数"""
    dataset_id: str                                    # 数据集ID
    threshold: float = 0.9                             # 相关系数阈值，高于此值的列对将被标记


class BinRequest(BaseModel):
    """分箱请求参数"""
    dataset_id: str                                    # 数据集ID
    column: str                                        # 需要分箱的列名
    n_bins: int = 5                                    # 分箱数量
    strategy: str = "quantile"                         # 分箱策略：quantile（等频）/ equal_width（等宽）
    labels: Optional[List[str]] = None                 # 分箱标签（可选）


class DatetimeExtractRequest(BaseModel):
    """日期特征提取请求参数"""
    dataset_id: str                                    # 数据集ID
    column: str                                        # 日期列名
    features: Optional[List[str]] = None               # 要提取的特征列表（可选，如 year, month, day, hour 等）


# ==================== 数据准备请求模型定义 ====================

class CleanStringsRequest(BaseModel):
    """字符串清洗请求参数"""
    dataset_id: str                                    # 数据集ID
    columns: Optional[List[str]] = None                # 指定清洗的列（可选，默认处理所有字符串列）
    strip: bool = True                                 # 是否去除首尾空白
    lowercase: bool = False                            # 是否转为小写
    uppercase: bool = False                            # 是否转为大写
    remove_special: bool = False                       # 是否移除特殊字符
    replace_spaces: bool = False                       # 是否替换空格
    custom_replacements: Optional[dict] = None         # 自定义替换规则 {目标文本: 替换文本}


class ConvertTypesRequest(BaseModel):
    """类型转换请求参数"""
    dataset_id: str                                    # 数据集ID
    conversions: dict                                  # 转换规则 {列名: 目标类型}
    errors: str = "coerce"                             # 错误处理方式：coerce（转为NaN）/ raise（抛出异常）/ ignore（忽略）
    date_format: Optional[str] = None                  # 日期格式字符串（转换日期类型时使用）


class AutoConvertRequest(BaseModel):
    """自动类型推断请求参数"""
    dataset_id: str                                    # 数据集ID
    infer_datetime: bool = True                        # 是否自动推断日期类型
    infer_numeric: bool = True                         # 是否自动推断数值类型
    infer_categorical: bool = True                     # 是否自动推断分类类型
    categorical_threshold: float = 0.05                # 分类阈值：唯一值占比低于此值时识别为分类类型


class NormalizeColumnsRequest(BaseModel):
    """列名标准化请求参数"""
    dataset_id: str                                    # 数据集ID
    case: str = "lower"                                # 大小写转换：lower（小写）/ upper（大写）/ title（首字母大写）/ capitalize
    separator: str = "_"                               # 分隔符
    remove_special: bool = True                        # 是否移除特殊字符
    custom_mapping: Optional[dict] = None              # 自定义列名映射 {原列名: 新列名}


class ValidateDataRequest(BaseModel):
    """数据验证请求参数"""
    dataset_id: str                                    # 数据集ID
    rules: List[dict]                                  # 验证规则列表


class SelectColumnsRequest(BaseModel):
    """列选择请求参数"""
    dataset_id: str                                    # 数据集ID
    columns: List[str]                                 # 列名列表
    mode: str = "keep"                                 # 模式：keep（保留指定列）/ drop（删除指定列）


class FilterRowsRequest(BaseModel):
    """行过滤请求参数"""
    dataset_id: str                                    # 数据集ID
    conditions: List[dict]                             # 过滤条件列表
    mode: str = "and"                                  # 条件组合模式：and（与）/ or（或）


class MathTransformRequest(BaseModel):
    """数学变换请求参数"""
    dataset_id: str                                    # 数据集ID
    columns: List[str]                                 # 需要变换的列名列表
    transform: str = "log"                             # 变换类型：log（对数）/ sqrt（平方根）/ exp（指数）/ reciprocal（倒数）等
    add_constant: float = 0                            # 变换前添加的常量（如 log(x+1) 中的 1）


class ColumnArithmeticRequest(BaseModel):
    """列运算请求参数"""
    dataset_id: str                                    # 数据集ID
    operation: str                                     # 运算类型：add/subtract/multiply/divide
    columns: List[str]                                 # 参与运算的列名列表
    new_column: str                                    # 结果列名
    constant: Optional[float] = None                   # 运算常量（可选）


class PivotRequest(BaseModel):
    """透视表请求参数"""
    dataset_id: str                                    # 数据集ID
    index: List[str]                                   # 行索引列
    columns: str                                       # 列索引列
    values: str                                        # 值列
    aggfunc: str = "sum"                               # 聚合函数：sum/mean/count/min/max 等
    fill_value: Optional[float] = None                 # 缺失值填充值


class MeltRequest(BaseModel):
    """宽转长请求参数"""
    dataset_id: str                                    # 数据集ID
    id_vars: List[str]                                 # 标识列（保持不变的列）
    value_vars: Optional[List[str]] = None             # 值列（要融化的列，可选，默认为其余所有列）
    var_name: str = "variable"                         # 变量名列名
    value_name: str = "value"                          # 值列名


class DateHierarchyRequest(BaseModel):
    """日期层级展开请求参数"""
    dataset_id: str                                    # 数据集ID
    date_column: str                                   # 日期列名
    hierarchies: Optional[List[str]] = None            # 层级列表（如 year, quarter, month, week, day）


class GroupAggregateRequest(BaseModel):
    """分组聚合请求参数"""
    dataset_id: str                                    # 数据集ID
    group_by: List[str]                                # 分组列列表
    aggregations: dict                                  # 聚合规则 {列名: [聚合函数列表]}


class CrosstabRequest(BaseModel):
    """交叉表请求参数"""
    dataset_id: str                                    # 数据集ID
    index: str                                         # 行变量
    columns: str                                       # 列变量
    values: Optional[str] = None                       # 值变量（可选）
    aggfunc: str = "count"                             # 聚合函数
    margins: bool = False                              # 是否显示汇总行/列
    normalize: Optional[str] = None                    # 归一化方式：index/column/all


class TimeAggregateRequest(BaseModel):
    """时间聚合请求参数"""
    dataset_id: str                                    # 数据集ID
    date_column: str                                   # 日期列名
    value_column: str                                  # 值列名
    freq: str = "M"                                    # 时间频率：D（日）/ W（周）/ M（月）/ Q（季）/ Y（年）等
    aggfunc: str = "sum"                               # 聚合函数


class HierarchicalSummaryRequest(BaseModel):
    """层级汇总请求参数"""
    dataset_id: str                                    # 数据集ID
    hierarchy: List[str]                               # 层级列列表（从高到低）
    value_column: str                                  # 值列名
    aggfunc: str = "sum"                               # 聚合函数


class DerivedColumnRequest(BaseModel):
    """派生列请求参数"""
    dataset_id: str                                    # 数据集ID
    new_column: str                                    # 新列名
    formula: str                                       # 计算公式（表达式字符串）
    column_mapping: Optional[dict] = None              # 公式中变量到列名的映射


class ConditionalColumnRequest(BaseModel):
    """条件列请求参数"""
    dataset_id: str                                    # 数据集ID
    new_column: str                                    # 新列名
    conditions: List[dict]                             # 条件规则列表 [{condition, value}]
    default_value: Optional[Any] = None                # 默认值（不满足任何条件时使用）


class TimeSeriesMetricsRequest(BaseModel):
    """时间序列指标请求参数"""
    dataset_id: str                                    # 数据集ID
    date_column: str                                   # 日期列名
    value_column: str                                  # 值列名
    metrics: Optional[List[str]] = None                # 指标列表（如 yoy, mom, moving_avg 等）
    group_by: Optional[List[str]] = None               # 分组列（可选）


class RankColumnRequest(BaseModel):
    """排名请求参数"""
    dataset_id: str                                    # 数据集ID
    column: str                                        # 需要排名的列名
    method: str = "average"                            # 排名方法：average/min/max/dense/ordinal
    ascending: bool = True                             # 是否升序排列
    group_by: Optional[List[str]] = None               # 分组列（可选，按组内排名）
    pct: bool = False                                  # 是否返回百分位排名


class StandardizeColumnRequest(BaseModel):
    """标准化请求参数"""
    dataset_id: str                                    # 数据集ID
    column: str                                        # 需要标准化的列名
    method: str = "zscore"                             # 标准化方法：zscore（Z分数）/ minmax（最小最大标准化）
    group_by: Optional[List[str]] = None               # 分组列（可选，按组内标准化）


class ApplyTemplateRequest(BaseModel):
    """应用指标模板请求参数"""
    dataset_id: str                                    # 数据集ID
    template_id: str                                   # 模板ID
    column_mapping: dict                               # 模板参数到数据列的映射
    new_column: Optional[str] = None                   # 结果列名（可选）


# ==================== 数据集操作请求模型定义 ====================

class SetUnionRequest(BaseModel):
    """数据集并集请求参数"""
    dataset_id1: str                                   # 第一个数据集ID
    dataset_id2: str                                   # 第二个数据集ID
    on: Optional[List[str]] = None                     # 用于去重的列（None = 所有列）
    keep: str = "first"                                # 重复值保留策略: 'first', 'last', False


class SetIntersectionRequest(BaseModel):
    """数据集交集请求参数"""
    dataset_id1: str                                   # 第一个数据集ID
    dataset_id2: str                                   # 第二个数据集ID
    on: Optional[List[str]] = None                     # 用于比较的列（None = 所有列）


class SetDifferenceRequest(BaseModel):
    """数据集差集请求参数"""
    dataset_id1: str                                   # 第一个数据集ID（被减数）
    dataset_id2: str                                   # 第二个数据集ID（减数）
    on: Optional[List[str]] = None                     # 用于比较的列（None = 所有列）
    direction: str = "left"                            # 'left' (df1 - df2), 'right' (df2 - df1), 'both' (对称差集)


class MergeDatasetsRequest(BaseModel):
    """数据集合并请求参数"""
    dataset_id1: str                                   # 左数据集ID
    dataset_id2: str                                   # 右数据集ID
    on: Optional[Union[str, List[str]]] = None         # 合并键列
    left_on: Optional[Union[str, List[str]]] = None    # 左数据集合并键
    right_on: Optional[Union[str, List[str]]] = None   # 右数据集合并键
    how: str = "inner"                                 # 合并方式: 'inner', 'left', 'right', 'outer', 'cross'
    suffixes: tuple = ("_x", "_y")                     # 重复列名后缀


class JoinDatasetsRequest(BaseModel):
    """数据集连接请求参数"""
    dataset_id1: str                                   # 左数据集ID
    dataset_id2: str                                   # 右数据集ID
    on: Optional[str] = None                           # 用于对齐的列
    how: str = "left"                                  # 连接方式: 'left', 'right', 'outer', 'inner'
    lsuffix: str = "_left"                             # 左表重复列后缀
    rsuffix: str = "_right"                            # 右表重复列后缀


class AppendRowsRequest(BaseModel):
    """追加行请求参数"""
    dataset_id: str                                    # 数据集ID
    rows: List[dict]                                   # 要追加的行列表
    ignore_index: bool = True                          # 是否忽略索引重新编号


class AppendColumnsRequest(BaseModel):
    """追加列请求参数"""
    dataset_id: str                                    # 数据集ID
    columns: dict                                      # 要追加的列字典 {列名: 值列表}


class InsertColumnRequest(BaseModel):
    """插入列请求参数"""
    dataset_id: str                                    # 数据集ID
    column: str                                        # 新列名
    values: List[Any]                                  # 列值列表
    position: Optional[int] = None                     # 插入位置（0-based）
    after: Optional[str] = None                        # 在某列之后插入


class TransposeDatasetRequest(BaseModel):
    """数据集转置请求参数"""
    dataset_id: str                                    # 数据集ID
    id_columns: Optional[List[str]] = None             # 保持不变的标识列
    var_name: str = "variable"                         # 变量名列名
    value_name: str = "value"                          # 值列名
    reset_index: bool = True                           # 是否重置索引


class PivotTransposeRequest(BaseModel):
    """透视转置请求参数"""
    dataset_id: str                                    # 数据集ID
    index: str                                         # 作为新行索引的列
    columns: str                                       # 作为新列名的列
    values: str                                        # 作为值的列
    aggfunc: str = "first"                             # 聚合函数


# ==================== 基础预处理接口 ====================

@router.post("/quality-report", response_model=SuccessResponse)
def get_quality_report(
    dataset_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    生成数据质量报告

    HTTP 方法: POST
    路径: /preprocessing/quality-report
    请求体参数:
        - dataset_id: str - 数据集ID
    返回值:
        - SuccessResponse 包含 data（数据质量报告，含各列统计信息）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
    依赖:
        - 需要有效的访问令牌
    """
    # 查询数据集并验证权限
    dataset = DatasetService.get_dataset_by_id(db, dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")

    # 加载数据并生成质量报告
    df = _load_dataframe(dataset.file_path)
    report = PreprocessingService.data_quality_report(df)
    return SuccessResponse(data=report)


@router.post("/missing-values", response_model=SuccessResponse)
def handle_missing_values(
    req: MissingValuesRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    处理缺失值

    HTTP 方法: POST
    路径: /preprocessing/missing-values
    请求体参数（MissingValuesRequest）:
        - dataset_id: str              - 数据集ID
        - strategy: str                - 处理策略（drop/fill_mean/fill_median/fill_mode/fill_constant/fill_ffill/fill_bfill/fill_interpolate）
        - columns: List[str]           - 指定处理的列（可选）
        - fill_value: Any              - 填充常量值（可选）
    返回值:
        - SuccessResponse 包含 data（处理结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    # 查询数据集并验证权限
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")

    # 加载数据并执行缺失值处理
    df = _load_dataframe(dataset.file_path)
    result = PreprocessingService.handle_missing_values(
        df, strategy=req.strategy, columns=req.columns, fill_value=req.fill_value
    )
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


# ==================== 数据清洗接口 ====================

@router.post("/clean-strings", response_model=SuccessResponse)
def clean_strings(req: CleanStringsRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    清洗字符串列

    HTTP 方法: POST
    路径: /preprocessing/clean-strings
    请求体参数（CleanStringsRequest）:
        - dataset_id: str              - 数据集ID
        - columns: List[str]           - 指定清洗的列（可选）
        - strip: bool                  - 是否去除首尾空白
        - lowercase: bool              - 是否转为小写
        - uppercase: bool              - 是否转为大写
        - remove_special: bool         - 是否移除特殊字符
        - replace_spaces: bool         - 是否替换空格
        - custom_replacements: dict    - 自定义替换规则
    返回值:
        - SuccessResponse 包含 data（处理结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DataCleaningService.clean_strings(df, columns=req.columns, strip=req.strip, lowercase=req.lowercase, uppercase=req.uppercase, remove_special=req.remove_special, replace_spaces=req.replace_spaces, custom_replacements=req.custom_replacements)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/convert-types", response_model=SuccessResponse)
def convert_types(req: ConvertTypesRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    转换列数据类型

    HTTP 方法: POST
    路径: /preprocessing/convert-types
    请求体参数（ConvertTypesRequest）:
        - dataset_id: str              - 数据集ID
        - conversions: dict            - 转换规则 {列名: 目标类型}
        - errors: str                  - 错误处理方式（coerce/raise/ignore）
        - date_format: str             - 日期格式（可选）
    返回值:
        - SuccessResponse 包含 data（处理结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DataCleaningService.convert_types(df, conversions=req.conversions, errors=req.errors, date_format=req.date_format)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/auto-convert-types", response_model=SuccessResponse)
def auto_convert_types(req: AutoConvertRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    自动推断并转换列数据类型

    HTTP 方法: POST
    路径: /preprocessing/auto-convert-types
    请求体参数（AutoConvertRequest）:
        - dataset_id: str              - 数据集ID
        - infer_datetime: bool         - 是否推断日期类型
        - infer_numeric: bool          - 是否推断数值类型
        - infer_categorical: bool      - 是否推断分类类型
        - categorical_threshold: float - 分类阈值
    返回值:
        - SuccessResponse 包含 data（处理结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DataCleaningService.auto_convert_types(df, infer_datetime=req.infer_datetime, infer_numeric=req.infer_numeric, infer_categorical=req.infer_categorical, categorical_threshold=req.categorical_threshold)
    return SuccessResponse(data=result)


@router.post("/normalize-columns", response_model=SuccessResponse)
def normalize_columns(req: NormalizeColumnsRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    标准化列名

    HTTP 方法: POST
    路径: /preprocessing/normalize-columns
    请求体参数（NormalizeColumnsRequest）:
        - dataset_id: str              - 数据集ID
        - case: str                    - 大小写转换方式（lower/upper/title/capitalize）
        - separator: str               - 分隔符
        - remove_special: bool         - 是否移除特殊字符
        - custom_mapping: dict         - 自定义列名映射
    返回值:
        - SuccessResponse 包含 data（处理结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DataCleaningService.normalize_column_names(df, case=req.case, separator=req.separator, remove_special=req.remove_special, custom_mapping=req.custom_mapping)
    return SuccessResponse(data=result)


@router.post("/validate", response_model=SuccessResponse)
def validate_data(req: ValidateDataRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    根据规则验证数据

    HTTP 方法: POST
    路径: /preprocessing/validate
    请求体参数（ValidateDataRequest）:
        - dataset_id: str              - 数据集ID
        - rules: List[dict]            - 验证规则列表
    返回值:
        - SuccessResponse 包含 data（验证结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DataCleaningService.validate_data(df, rules=req.rules)
    return SuccessResponse(data=result)


@router.post("/select-columns", response_model=SuccessResponse)
def select_columns(req: SelectColumnsRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    选择或排除列

    HTTP 方法: POST
    路径: /preprocessing/select-columns
    请求体参数（SelectColumnsRequest）:
        - dataset_id: str              - 数据集ID
        - columns: List[str]           - 列名列表
        - mode: str                    - 模式（keep 保留 / drop 删除）
    返回值:
        - SuccessResponse 包含 data（处理结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DataCleaningService.select_columns(df, columns=req.columns, mode=req.mode)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/filter-rows", response_model=SuccessResponse)
def filter_rows(req: FilterRowsRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    按条件过滤行

    HTTP 方法: POST
    路径: /preprocessing/filter-rows
    请求体参数（FilterRowsRequest）:
        - dataset_id: str              - 数据集ID
        - conditions: List[dict]       - 过滤条件列表
        - mode: str                    - 条件组合模式（and 与 / or 或）
    返回值:
        - SuccessResponse 包含 data（过滤结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DataCleaningService.filter_rows(df, conditions=req.conditions, mode=req.mode)
    return SuccessResponse(data=result)


# ==================== 数据转换接口 ====================

@router.post("/math-transform", response_model=SuccessResponse)
def math_transform(req: MathTransformRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    数学变换

    HTTP 方法: POST
    路径: /preprocessing/math-transform
    请求体参数（MathTransformRequest）:
        - dataset_id: str              - 数据集ID
        - columns: List[str]           - 需要变换的列名列表
        - transform: str               - 变换类型（log/sqrt/exp/reciprocal 等）
        - add_constant: float          - 变换前添加的常量
    返回值:
        - SuccessResponse 包含 data（处理结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DataTransformationService.math_transform(df, columns=req.columns, transform=req.transform, add_constant=req.add_constant)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/column-arithmetic", response_model=SuccessResponse)
def column_arithmetic(req: ColumnArithmeticRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    列间算术运算

    HTTP 方法: POST
    路径: /preprocessing/column-arithmetic
    请求体参数（ColumnArithmeticRequest）:
        - dataset_id: str              - 数据集ID
        - operation: str               - 运算类型（add/subtract/multiply/divide）
        - columns: List[str]           - 参与运算的列名列表
        - new_column: str              - 结果列名
        - constant: float              - 运算常量（可选）
    返回值:
        - SuccessResponse 包含 data（处理结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DataTransformationService.column_arithmetic(df, operation=req.operation, columns=req.columns, new_column=req.new_column, constant=req.constant)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/pivot", response_model=SuccessResponse)
def pivot_table(req: PivotRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    创建透视表

    HTTP 方法: POST
    路径: /preprocessing/pivot
    请求体参数（PivotRequest）:
        - dataset_id: str              - 数据集ID
        - index: List[str]             - 行索引列
        - columns: str                 - 列索引列
        - values: str                  - 值列
        - aggfunc: str                 - 聚合函数（sum/mean/count/min/max 等）
        - fill_value: float            - 缺失值填充值（可选）
    返回值:
        - SuccessResponse 包含 data（透视表结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DataTransformationService.pivot_table(df, index=req.index, columns=req.columns, values=req.values, aggfunc=req.aggfunc, fill_value=req.fill_value)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/melt", response_model=SuccessResponse)
def melt_table(req: MeltRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    宽格式转长格式（Melt）

    HTTP 方法: POST
    路径: /preprocessing/melt
    请求体参数（MeltRequest）:
        - dataset_id: str              - 数据集ID
        - id_vars: List[str]           - 标识列（保持不变的列）
        - value_vars: List[str]        - 值列（要融化的列，可选）
        - var_name: str                - 变量名列名
        - value_name: str              - 值列名
    返回值:
        - SuccessResponse 包含 data（转换结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DataTransformationService.melt_table(df, id_vars=req.id_vars, value_vars=req.value_vars, var_name=req.var_name, value_name=req.value_name)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/date-hierarchy", response_model=SuccessResponse)
def date_hierarchy(req: DateHierarchyRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    将日期列展开为层级时间维度

    HTTP 方法: POST
    路径: /preprocessing/date-hierarchy
    请求体参数（DateHierarchyRequest）:
        - dataset_id: str              - 数据集ID
        - date_column: str             - 日期列名
        - hierarchies: List[str]       - 层级列表（year/quarter/month/week/day 等）
    返回值:
        - SuccessResponse 包含 data（展开结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DataTransformationService.expand_date_hierarchy(df, date_column=req.date_column, hierarchies=req.hierarchies)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


# ==================== 数据聚合接口 ====================

@router.post("/group-aggregate", response_model=SuccessResponse)
def group_aggregate(req: GroupAggregateRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    分组聚合

    HTTP 方法: POST
    路径: /preprocessing/group-aggregate
    请求体参数（GroupAggregateRequest）:
        - dataset_id: str              - 数据集ID
        - group_by: List[str]          - 分组列列表
        - aggregations: dict           - 聚合规则 {列名: [聚合函数列表]}
    返回值:
        - SuccessResponse 包含 data（聚合结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DataAggregationService.group_aggregate(df, group_by=req.group_by, aggregations=req.aggregations)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/crosstab", response_model=SuccessResponse)
def crosstab(req: CrosstabRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    创建交叉表

    HTTP 方法: POST
    路径: /preprocessing/crosstab
    请求体参数（CrosstabRequest）:
        - dataset_id: str              - 数据集ID
        - index: str                   - 行变量
        - columns: str                 - 列变量
        - values: str                  - 值变量（可选）
        - aggfunc: str                 - 聚合函数
        - margins: bool                - 是否显示汇总行/列
        - normalize: str               - 归一化方式（index/column/all）
    返回值:
        - SuccessResponse 包含 data（交叉表结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DataAggregationService.crosstab(df, index=req.index, columns=req.columns, values=req.values, aggfunc=req.aggfunc, margins=req.margins, normalize=req.normalize)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/time-aggregate", response_model=SuccessResponse)
def time_aggregate(req: TimeAggregateRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    按时间周期聚合

    HTTP 方法: POST
    路径: /preprocessing/time-aggregate
    请求体参数（TimeAggregateRequest）:
        - dataset_id: str              - 数据集ID
        - date_column: str             - 日期列名
        - value_column: str            - 值列名
        - freq: str                    - 时间频率（D/W/M/Q/Y 等）
        - aggfunc: str                 - 聚合函数
    返回值:
        - SuccessResponse 包含 data（聚合结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DataAggregationService.time_aggregate(df, date_column=req.date_column, value_column=req.value_column, freq=req.freq, aggfunc=req.aggfunc)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/hierarchical-summary", response_model=SuccessResponse)
def hierarchical_summary(req: HierarchicalSummaryRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    生成层级汇总（含小计）

    HTTP 方法: POST
    路径: /preprocessing/hierarchical-summary
    请求体参数（HierarchicalSummaryRequest）:
        - dataset_id: str              - 数据集ID
        - hierarchy: List[str]         - 层级列列表（从高到低）
        - value_column: str            - 值列名
        - aggfunc: str                 - 聚合函数
    返回值:
        - SuccessResponse 包含 data（层级汇总结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DataAggregationService.hierarchical_summary(df, hierarchy=req.hierarchy, value_column=req.value_column, aggfunc=req.aggfunc)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


# ==================== 指标定义接口 ====================

@router.post("/derived-column", response_model=SuccessResponse)
def derived_column(req: DerivedColumnRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    使用公式创建派生列

    HTTP 方法: POST
    路径: /preprocessing/derived-column
    请求体参数（DerivedColumnRequest）:
        - dataset_id: str              - 数据集ID
        - new_column: str              - 新列名
        - formula: str                 - 计算公式（表达式字符串）
        - column_mapping: dict         - 公式中变量到列名的映射
    返回值:
        - SuccessResponse 包含 data（处理结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = MetricDefinitionService.create_derived_column(df, new_column=req.new_column, formula=req.formula, column_mapping=req.column_mapping)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/conditional-column", response_model=SuccessResponse)
def conditional_column(req: ConditionalColumnRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    基于条件逻辑创建列

    HTTP 方法: POST
    路径: /preprocessing/conditional-column
    请求体参数（ConditionalColumnRequest）:
        - dataset_id: str              - 数据集ID
        - new_column: str              - 新列名
        - conditions: List[dict]       - 条件规则列表 [{condition, value}]
        - default_value: Any           - 默认值（可选）
    返回值:
        - SuccessResponse 包含 data（处理结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = MetricDefinitionService.create_conditional_column(df, new_column=req.new_column, conditions=req.conditions, default_value=req.default_value)
    return SuccessResponse(data=result)


@router.post("/time-series-metrics", response_model=SuccessResponse)
def time_series_metrics(req: TimeSeriesMetricsRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    计算时间序列指标

    HTTP 方法: POST
    路径: /preprocessing/time-series-metrics
    请求体参数（TimeSeriesMetricsRequest）:
        - dataset_id: str              - 数据集ID
        - date_column: str             - 日期列名
        - value_column: str            - 值列名
        - metrics: List[str]           - 指标列表（yoy/mom/moving_avg 等）
        - group_by: List[str]          - 分组列（可选）
    返回值:
        - SuccessResponse 包含 data（计算结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = MetricDefinitionService.time_series_metrics(df, date_column=req.date_column, value_column=req.value_column, metrics=req.metrics, group_by=req.group_by)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/rank-column", response_model=SuccessResponse)
def rank_column(req: RankColumnRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    计算列排名

    HTTP 方法: POST
    路径: /preprocessing/rank-column
    请求体参数（RankColumnRequest）:
        - dataset_id: str              - 数据集ID
        - column: str                  - 需要排名的列名
        - method: str                  - 排名方法（average/min/max/dense/ordinal）
        - ascending: bool              - 是否升序排列
        - group_by: List[str]          - 分组列（可选，按组内排名）
        - pct: bool                    - 是否返回百分位排名
    返回值:
        - SuccessResponse 包含 data（处理结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = MetricDefinitionService.rank_column(df, column=req.column, method=req.method, ascending=req.ascending, group_by=req.group_by, pct=req.pct)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/standardize-column", response_model=SuccessResponse)
def standardize_column(req: StandardizeColumnRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    标准化列

    HTTP 方法: POST
    路径: /preprocessing/standardize-column
    请求体参数（StandardizeColumnRequest）:
        - dataset_id: str              - 数据集ID
        - column: str                  - 需要标准化的列名
        - method: str                  - 标准化方法（zscore/minmax）
        - group_by: List[str]          - 分组列（可选，按组内标准化）
    返回值:
        - SuccessResponse 包含 data（处理结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = MetricDefinitionService.standardize_column(df, column=req.column, method=req.method, group_by=req.group_by)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.get("/metric-templates", response_model=SuccessResponse)
def list_metric_templates():
    """
    获取所有可用的指标模板列表

    HTTP 方法: GET
    路径: /preprocessing/metric-templates
    返回值:
        - SuccessResponse 包含 data（指标模板列表）
    说明:
        - 该接口无需用户认证
    """
    result = MetricDefinitionService.list_metric_templates()
    return SuccessResponse(data=result)


@router.post("/apply-template", response_model=SuccessResponse)
def apply_template(req: ApplyTemplateRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    应用预定义的指标模板

    HTTP 方法: POST
    路径: /preprocessing/apply-template
    请求体参数（ApplyTemplateRequest）:
        - dataset_id: str              - 数据集ID
        - template_id: str             - 模板ID
        - column_mapping: dict         - 模板参数到数据列的映射
        - new_column: str              - 结果列名（可选）
    返回值:
        - SuccessResponse 包含 data（处理结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = MetricDefinitionService.apply_metric_template(df, template_id=req.template_id, column_mapping=req.column_mapping, new_column=req.new_column)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/detect-outliers", response_model=SuccessResponse)
def detect_outliers(
    req: OutlierDetectRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    检测异常值

    HTTP 方法: POST
    路径: /preprocessing/detect-outliers
    请求体参数（OutlierDetectRequest）:
        - dataset_id: str              - 数据集ID
        - columns: List[str]           - 指定检测的列（可选）
        - method: str                  - 检测方法（iqr/zscore）
        - factor: float                - 检测因子
    返回值:
        - SuccessResponse 包含 data（异常值检测结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 检测失败
    依赖:
        - 需要有效的访问令牌
    """
    # 查询数据集并验证权限
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")

    # 加载数据并执行异常值检测
    df = _load_dataframe(dataset.file_path)
    result = PreprocessingService.detect_outliers(
        df, columns=req.columns, method=req.method, factor=req.factor
    )
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/handle-outliers", response_model=SuccessResponse)
def handle_outliers(
    req: OutlierHandleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    处理异常值

    HTTP 方法: POST
    路径: /preprocessing/handle-outliers
    请求体参数（OutlierHandleRequest）:
        - dataset_id: str              - 数据集ID
        - columns: List[str]           - 指定处理的列（可选）
        - method: str                  - 检测方法（iqr/zscore）
        - factor: float                - 检测因子
        - action: str                  - 处理方式（clip/remove/replace_nan）
    返回值:
        - SuccessResponse 包含 data（处理结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    # 查询数据集并验证权限
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")

    # 加载数据并执行异常值处理
    df = _load_dataframe(dataset.file_path)
    result = PreprocessingService.handle_outliers(
        df, columns=req.columns, method=req.method, factor=req.factor, action=req.action
    )
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/duplicates", response_model=SuccessResponse)
def handle_duplicates(
    req: DuplicateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    检测或删除重复行

    HTTP 方法: POST
    路径: /preprocessing/duplicates
    请求体参数（DuplicateRequest）:
        - dataset_id: str              - 数据集ID
        - subset: List[str]            - 判断重复的列子集（可选）
        - action: str                  - 处理方式（remove/mark）
        - keep: str                    - 保留策略（first/last）
    返回值:
        - SuccessResponse 包含 data（处理结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 处理失败
    依赖:
        - 需要有效的访问令牌
    """
    # 查询数据集并验证权限
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")

    # 加载数据并执行重复值处理
    df = _load_dataframe(dataset.file_path)
    result = PreprocessingService.handle_duplicates(
        df, subset=req.subset, action=req.action, keep=req.keep
    )
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/encode", response_model=SuccessResponse)
def encode_columns(
    req: EncodeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    编码分类列

    HTTP 方法: POST
    路径: /preprocessing/encode
    请求体参数（EncodeRequest）:
        - dataset_id: str              - 数据集ID
        - columns: List[str]           - 需要编码的列名列表
        - method: str                  - 编码方法（onehot/label/ordinal）
        - drop_first: bool             - 是否删除独热编码的第一列
    返回值:
        - SuccessResponse 包含 data（编码结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 编码失败
    依赖:
        - 需要有效的访问令牌
    """
    # 查询数据集并验证权限
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")

    # 加载数据并执行编码转换
    df = _load_dataframe(dataset.file_path)
    result = PreprocessingService.encode_columns(
        df, columns=req.columns, method=req.method, drop_first=req.drop_first
    )
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/scale", response_model=SuccessResponse)
def scale_columns(
    req: ScaleRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    缩放数值列

    HTTP 方法: POST
    路径: /preprocessing/scale
    请求体参数（ScaleRequest）:
        - dataset_id: str              - 数据集ID
        - columns: List[str]           - 指定缩放的列（可选，默认处理所有数值列）
        - method: str                  - 缩放方法（standard/minmax/robust/maxabs）
    返回值:
        - SuccessResponse 包含 data（缩放结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 缩放失败
    依赖:
        - 需要有效的访问令牌
    """
    # 查询数据集并验证权限
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")

    # 加载数据并执行特征缩放
    df = _load_dataframe(dataset.file_path)
    result = PreprocessingService.scale_columns(
        df, columns=req.columns, method=req.method
    )
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/filter-variance", response_model=SuccessResponse)
def filter_by_variance(
    req: VarianceFilterRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    按方差阈值过滤列

    HTTP 方法: POST
    路径: /preprocessing/filter-variance
    请求体参数（VarianceFilterRequest）:
        - dataset_id: str              - 数据集ID
        - threshold: float             - 方差阈值（低于此值的列将被过滤）
    返回值:
        - SuccessResponse 包含 data（过滤结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 过滤失败
    依赖:
        - 需要有效的访问令牌
    """
    # 查询数据集并验证权限
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")

    # 加载数据并执行方差过滤
    df = _load_dataframe(dataset.file_path)
    result = PreprocessingService.filter_by_variance(df, threshold=req.threshold)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/filter-correlation", response_model=SuccessResponse)
def filter_by_correlation(
    req: CorrelationFilterRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    过滤高相关列对

    HTTP 方法: POST
    路径: /preprocessing/filter-correlation
    请求体参数（CorrelationFilterRequest）:
        - dataset_id: str              - 数据集ID
        - threshold: float             - 相关系数阈值（高于此值的列对将被标记）
    返回值:
        - SuccessResponse 包含 data（过滤结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 过滤失败
    依赖:
        - 需要有效的访问令牌
    """
    # 查询数据集并验证权限
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")

    # 加载数据并执行相关性过滤
    df = _load_dataframe(dataset.file_path)
    result = PreprocessingService.filter_by_correlation(df, threshold=req.threshold)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/bin", response_model=SuccessResponse)
def bin_column(
    req: BinRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    将数值列分箱为分类列

    HTTP 方法: POST
    路径: /preprocessing/bin
    请求体参数（BinRequest）:
        - dataset_id: str              - 数据集ID
        - column: str                  - 需要分箱的列名
        - n_bins: int                  - 分箱数量
        - strategy: str                - 分箱策略（quantile 等频 / equal_width 等宽）
        - labels: List[str]            - 分箱标签（可选）
    返回值:
        - SuccessResponse 包含 data（分箱结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 分箱失败
    依赖:
        - 需要有效的访问令牌
    """
    # 查询数据集并验证权限
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")

    # 加载数据并执行分箱操作
    df = _load_dataframe(dataset.file_path)
    result = PreprocessingService.bin_column(
        df, column=req.column, n_bins=req.n_bins, strategy=req.strategy, labels=req.labels
    )
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/extract-datetime", response_model=SuccessResponse)
def extract_datetime_features(
    req: DatetimeExtractRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    从日期列提取特征

    HTTP 方法: POST
    路径: /preprocessing/extract-datetime
    请求体参数（DatetimeExtractRequest）:
        - dataset_id: str              - 数据集ID
        - column: str                  - 日期列名
        - features: List[str]          - 要提取的特征列表（可选，如 year/month/day/hour 等）
    返回值:
        - SuccessResponse 包含 data（提取结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 提取失败
    依赖:
        - 需要有效的访问令牌
    """
    # 查询数据集并验证权限
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")

    # 加载数据并执行日期特征提取
    df = _load_dataframe(dataset.file_path)
    result = PreprocessingService.extract_datetime_features(
        df, column=req.column, features=req.features
    )
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


# ==================== 数据集操作接口 ====================

def _load_two_datasets(db: Session, dataset_id1: str, dataset_id2: str, current_user: User):
    """辅助函数：加载两个数据集并验证权限"""
    # 加载第一个数据集
    dataset1 = DatasetService.get_dataset_by_id(db, dataset_id1)
    if not dataset1:
        raise HTTPException(status_code=404, detail="Dataset 1 not found")
    project1 = ProjectService.get_project_by_id(db, dataset1.project_id)
    if project1 and project1.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized for dataset 1")
    if not dataset1.file_path or not os.path.exists(dataset1.file_path):
        raise HTTPException(status_code=404, detail="Dataset 1 file not found")
    df1 = _load_dataframe(dataset1.file_path)

    # 加载第二个数据集
    dataset2 = DatasetService.get_dataset_by_id(db, dataset_id2)
    if not dataset2:
        raise HTTPException(status_code=404, detail="Dataset 2 not found")
    project2 = ProjectService.get_project_by_id(db, dataset2.project_id)
    if project2 and project2.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized for dataset 2")
    if not dataset2.file_path or not os.path.exists(dataset2.file_path):
        raise HTTPException(status_code=404, detail="Dataset 2 file not found")
    df2 = _load_dataframe(dataset2.file_path)

    return df1, df2


@router.post("/set-union", response_model=SuccessResponse)
def set_union(req: SetUnionRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    数据集并集操作 - 合并两个数据集并去重

    HTTP 方法: POST
    路径: /preprocessing/set-union
    请求体参数（SetUnionRequest）:
        - dataset_id1: str              - 第一个数据集ID
        - dataset_id2: str              - 第二个数据集ID
        - on: List[str]                 - 用于去重的列（可选）
        - keep: str                     - 重复值保留策略（first/last）
    返回值:
        - SuccessResponse 包含 data（并集结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 操作失败
    依赖:
        - 需要有效的访问令牌
    """
    df1, df2 = _load_two_datasets(db, req.dataset_id1, req.dataset_id2, current_user)
    result = DatasetOperationService.set_union(df1, df2, on=req.on, keep=req.keep)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/set-intersection", response_model=SuccessResponse)
def set_intersection(req: SetIntersectionRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    数据集交集操作 - 返回两个数据集共有的记录

    HTTP 方法: POST
    路径: /preprocessing/set-intersection
    请求体参数（SetIntersectionRequest）:
        - dataset_id1: str              - 第一个数据集ID
        - dataset_id2: str              - 第二个数据集ID
        - on: List[str]                 - 用于比较的列（可选）
    返回值:
        - SuccessResponse 包含 data（交集结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 操作失败
    依赖:
        - 需要有效的访问令牌
    """
    df1, df2 = _load_two_datasets(db, req.dataset_id1, req.dataset_id2, current_user)
    result = DatasetOperationService.set_intersection(df1, df2, on=req.on)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/set-difference", response_model=SuccessResponse)
def set_difference(req: SetDifferenceRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    数据集差集操作 - 返回在第一个数据集但不在第二个数据集中的记录

    HTTP 方法: POST
    路径: /preprocessing/set-difference
    请求体参数（SetDifferenceRequest）:
        - dataset_id1: str              - 第一个数据集ID（被减数）
        - dataset_id2: str              - 第二个数据集ID（减数）
        - on: List[str]                 - 用于比较的列（可选）
        - direction: str                - 方向: 'left' (df1-df2), 'right' (df2-df1), 'both' (对称差集)
    返回值:
        - SuccessResponse 包含 data（差集结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 操作失败
    依赖:
        - 需要有效的访问令牌
    """
    df1, df2 = _load_two_datasets(db, req.dataset_id1, req.dataset_id2, current_user)
    result = DatasetOperationService.set_difference(df1, df2, on=req.on, direction=req.direction)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/merge-datasets", response_model=SuccessResponse)
def merge_datasets(req: MergeDatasetsRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    合并两个数据集（SQL-style join）

    HTTP 方法: POST
    路径: /preprocessing/merge-datasets
    请求体参数（MergeDatasetsRequest）:
        - dataset_id1: str              - 左数据集ID
        - dataset_id2: str              - 右数据集ID
        - on: Union[str, List[str]]     - 合并键列
        - left_on: Union[str, List[str]] - 左数据集合并键
        - right_on: Union[str, List[str]] - 右数据集合并键
        - how: str                      - 合并方式: 'inner', 'left', 'right', 'outer', 'cross'
        - suffixes: tuple               - 重复列名后缀
    返回值:
        - SuccessResponse 包含 data（合并结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 操作失败
    依赖:
        - 需要有效的访问令牌
    """
    df1, df2 = _load_two_datasets(db, req.dataset_id1, req.dataset_id2, current_user)
    result = DatasetOperationService.merge_datasets(
        df1, df2, on=req.on, left_on=req.left_on, right_on=req.right_on,
        how=req.how, suffixes=req.suffixes
    )
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/join-datasets", response_model=SuccessResponse)
def join_datasets(req: JoinDatasetsRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    基于索引的数据集连接

    HTTP 方法: POST
    路径: /preprocessing/join-datasets
    请求体参数（JoinDatasetsRequest）:
        - dataset_id1: str              - 左数据集ID
        - dataset_id2: str              - 右数据集ID
        - on: str                       - 用于对齐的列
        - how: str                      - 连接方式: 'left', 'right', 'outer', 'inner'
        - lsuffix: str                  - 左表重复列后缀
        - rsuffix: str                  - 右表重复列后缀
    返回值:
        - SuccessResponse 包含 data（连接结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 操作失败
    依赖:
        - 需要有效的访问令牌
    """
    df1, df2 = _load_two_datasets(db, req.dataset_id1, req.dataset_id2, current_user)
    result = DatasetOperationService.join_datasets(
        df1, df2, on=req.on, how=req.how, lsuffix=req.lsuffix, rsuffix=req.rsuffix
    )
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/append-rows", response_model=SuccessResponse)
def append_rows(req: AppendRowsRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    向数据集追加行

    HTTP 方法: POST
    路径: /preprocessing/append-rows
    请求体参数（AppendRowsRequest）:
        - dataset_id: str               - 数据集ID
        - rows: List[dict]              - 要追加的行列表
        - ignore_index: bool            - 是否忽略索引重新编号
    返回值:
        - SuccessResponse 包含 data（追加结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 操作失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DatasetOperationService.append_rows(df, rows=req.rows, ignore_index=req.ignore_index)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/append-columns", response_model=SuccessResponse)
def append_columns(req: AppendColumnsRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    向数据集追加列

    HTTP 方法: POST
    路径: /preprocessing/append-columns
    请求体参数（AppendColumnsRequest）:
        - dataset_id: str               - 数据集ID
        - columns: dict                 - 要追加的列字典 {列名: 值列表}
    返回值:
        - SuccessResponse 包含 data（追加结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 操作失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DatasetOperationService.append_columns(df, columns=req.columns)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/insert-column", response_model=SuccessResponse)
def insert_column(req: InsertColumnRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    在指定位置插入列

    HTTP 方法: POST
    路径: /preprocessing/insert-column
    请求体参数（InsertColumnRequest）:
        - dataset_id: str               - 数据集ID
        - column: str                   - 新列名
        - values: List[Any]             - 列值列表
        - position: int                 - 插入位置（0-based，可选）
        - after: str                    - 在某列之后插入（可选，优先级高于 position）
    返回值:
        - SuccessResponse 包含 data（插入结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 操作失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DatasetOperationService.insert_column(
        df, column=req.column, values=req.values, position=req.position, after=req.after
    )
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/transpose-dataset", response_model=SuccessResponse)
def transpose_dataset(req: TransposeDatasetRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    转置数据集（行变列，列变行）

    HTTP 方法: POST
    路径: /preprocessing/transpose-dataset
    请求体参数（TransposeDatasetRequest）:
        - dataset_id: str               - 数据集ID
        - id_columns: List[str]         - 保持不变的标识列（可选）
        - var_name: str                 - 变量名列名
        - value_name: str               - 值列名
        - reset_index: bool             - 是否重置索引
    返回值:
        - SuccessResponse 包含 data（转置结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 操作失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DatasetOperationService.transpose_dataset(
        df, id_columns=req.id_columns, var_name=req.var_name,
        value_name=req.value_name, reset_index=req.reset_index
    )
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)


@router.post("/pivot-transpose", response_model=SuccessResponse)
def pivot_transpose(req: PivotTransposeRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    透视转置 - 将长格式转为宽格式

    HTTP 方法: POST
    路径: /preprocessing/pivot-transpose
    请求体参数（PivotTransposeRequest）:
        - dataset_id: str               - 数据集ID
        - index: str                    - 作为新行索引的列
        - columns: str                  - 作为新列名的列
        - values: str                   - 作为值的列
        - aggfunc: str                  - 聚合函数
    返回值:
        - SuccessResponse 包含 data（透视转置结果）
    异常:
        - 404: 数据集或数据文件不存在
        - 403: 无权访问该数据集
        - 400: 操作失败
    依赖:
        - 需要有效的访问令牌
    """
    dataset = DatasetService.get_dataset_by_id(db, req.dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    if not dataset.file_path or not os.path.exists(dataset.file_path):
        raise HTTPException(status_code=404, detail="Dataset file not found")
    df = _load_dataframe(dataset.file_path)
    result = DatasetOperationService.pivot_transpose(
        df, index=req.index, columns=req.columns, values=req.values, aggfunc=req.aggfunc
    )
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return SuccessResponse(data=result)
