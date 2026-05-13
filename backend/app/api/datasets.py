"""
数据集管理 API（Datasets API）

本模块提供数据集资源的 REST 接口，支持数据集的上传、预览、增删改查操作。
所有接口均以 /datasets 为路由前缀，且需要用户认证。

接口列表：
- GET    /datasets              - 获取指定项目下的数据集列表
- GET    /datasets/{id}         - 获取指定数据集详情
- POST   /datasets/upload       - 上传数据集文件（支持 CSV、TSV、Excel 等格式）
- PUT    /datasets/{id}         - 更新指定数据集
- DELETE /datasets/{id}         - 删除指定数据集
- GET    /datasets/{id}/preview - 预览指定数据集的前N行数据
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.dataset import DatasetCreate, DatasetUpdate, DatasetResponse
from app.schemas.common import SuccessResponse
from app.services.dataset_service import DatasetService
from app.services.project_service import ProjectService
from app.models.user import User
from app.api.deps import get_current_user
import pandas as pd
import os
from app.config import settings
import uuid

# 创建数据集路由器，所有路由以 /datasets 为前缀，标签为 "Datasets"
router = APIRouter(prefix="/datasets", tags=["Datasets"])


@router.get("", response_model=SuccessResponse)
def list_datasets(
        project_id: str = None,
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取数据集列表

    HTTP 方法: GET
    路径: /datasets
    查询参数:
        - project_id: str - 项目ID（可选，不传则返回空列表）
        - skip: int      - 分页偏移量，默认 0
        - limit: int     - 每页最大数量，默认 100
    返回值:
        - SuccessResponse 包含 data（items: 数据集列表, total: 总数）
    异常:
        - 403: 无权访问该项目
    依赖:
        - 需要有效的访问令牌
    """
    if project_id:
        # 验证当前用户是否为项目所有者
        if not ProjectService.is_project_owner(db, project_id, current_user.id):
            raise HTTPException(status_code=403, detail="Not authorized")
        datasets = DatasetService.get_datasets_by_project(db, project_id, skip, limit)
    else:
        # 未指定项目ID时返回空列表
        datasets = []

    return SuccessResponse(
        data={
            "items": [DatasetResponse.model_validate(d).model_dump() for d in datasets],
            "total": len(datasets)
        }
    )


@router.get("/{dataset_id}", response_model=SuccessResponse)
def get_dataset(
        dataset_id: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取指定数据集详情

    HTTP 方法: GET
    路径: /datasets/{dataset_id}
    路径参数:
        - dataset_id: str - 数据集ID
    返回值:
        - SuccessResponse 包含 data（数据集详情 DatasetResponse）
    异常:
        - 404: 数据集不存在
        - 403: 无权访问该数据集
    依赖:
        - 需要有效的访问令牌
    """
    # 根据ID查询数据集
    dataset = DatasetService.get_dataset_by_id(db, dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    # 通过关联项目验证权限
    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    return SuccessResponse(data=DatasetResponse.model_validate(dataset).model_dump())


@router.post("/upload", response_model=SuccessResponse)
async def upload_dataset(
        file: UploadFile = File(...),
        project_id: str = Form(...),
        name: str = Form(None),
        description: str = Form(None),
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    上传数据集文件

    HTTP 方法: POST
    路径: /datasets/upload
    请求格式: multipart/form-data
    表单参数:
        - file: UploadFile - 数据文件（必填，支持 CSV/TSV/TXT/XLSX/XLS）
        - project_id: str  - 所属项目ID（必填）
        - name: str        - 数据集名称（可选，默认使用文件名）
        - description: str - 数据集描述（可选）
    返回值:
        - SuccessResponse 包含 message 和 data（数据集详情 DatasetResponse）
    异常:
        - 403: 无权向该项目上传数据集
    处理流程:
        1. 验证项目权限
        2. 保存文件到服务器（使用 UUID 重命名避免冲突）
        3. 创建数据集记录
        4. 自动解析文件前1000行，提取列信息（类型、空值数、是否数值型）
    依赖:
        - 需要有效的访问令牌
    """
    # 验证当前用户是否为项目所有者
    if not ProjectService.is_project_owner(db, project_id, current_user.id):
        raise HTTPException(status_code=403, detail="Not authorized")

    # 构建上传目录路径：{upload_dir}/{project_id}/
    upload_dir = os.path.join(settings.upload_dir, project_id)
    os.makedirs(upload_dir, exist_ok=True)

    # 提取文件扩展名，使用 UUID 生成唯一文件名以避免冲突
    file_ext = file.filename.split(".")[-1].lower() if "." in file.filename else "csv"
    file_name = f"{uuid.uuid4()}.{file_ext}"
    file_path = os.path.join(upload_dir, file_name)

    # 读取上传文件内容并写入磁盘
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    # 构建数据集创建参数
    dataset_data = DatasetCreate(
        name=name or file.filename,  # 未指定名称时使用原始文件名
        description=description,
        project_id=project_id
    )
    # 在数据库中创建数据集记录
    dataset = DatasetService.create_dataset(db, dataset_data, file_path, file_ext)

    # 尝试解析文件前1000行，提取元数据信息（列类型、空值数等）
    try:
        df = None
        if file_ext in ["csv", "tsv", "txt"]:
            df = pd.read_csv(file_path, nrows=1000)
        elif file_ext in ["xlsx", "xls"]:
            df = pd.read_excel(file_path, nrows=1000)

        if df is not None and not df.empty:
            # 遍历每一列，收集列元数据信息
            column_info = []
            for col in df.columns:
                col_type = str(df[col].dtype)
                column_info.append({
                    "name": col,                                    # 列名
                    "type": col_type,                               # 数据类型
                    "null_count": int(df[col].isnull().sum()),      # 空值数量
                    "is_numeric": col_type in ["int64", "float64"]  # 是否为数值类型
                })

            # 更新数据集元数据：行数、列数、列信息、状态设为就绪
            dataset = DatasetService.update_dataset_metadata(db, dataset.id, {
                "row_count": len(df),
                "column_count": len(df.columns),
                "column_info": column_info,
                "status": "ready"
            })

    except Exception as e:
        # 解析失败时更新数据集状态为错误，记录错误信息
        dataset = DatasetService.update_dataset_metadata(db, dataset.id, {
            "status": "error",
            "error_message": str(e)
        })

    return SuccessResponse(
        message="Dataset uploaded successfully",
        data=DatasetResponse.model_validate(dataset).model_dump()
    )


@router.put("/{dataset_id}", response_model=SuccessResponse)
def update_dataset(
        dataset_id: str,
        dataset_data: DatasetUpdate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    更新指定数据集

    HTTP 方法: PUT
    路径: /datasets/{dataset_id}
    路径参数:
        - dataset_id: str - 数据集ID
    请求体参数（DatasetUpdate）:
        - name: str        - 数据集名称（可选）
        - description: str - 数据集描述（可选）
    返回值:
        - SuccessResponse 包含 message 和 data（更新后的数据集详情）
    异常:
        - 404: 数据集不存在
        - 403: 无权修改该数据集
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

    # 执行更新操作
    updated = DatasetService.update_dataset(db, dataset_id, dataset_data)
    return SuccessResponse(
        message="Dataset updated successfully",
        data=DatasetResponse.model_validate(updated).model_dump()
    )


@router.delete("/{dataset_id}", response_model=SuccessResponse)
def delete_dataset(
        dataset_id: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    删除指定数据集

    HTTP 方法: DELETE
    路径: /datasets/{dataset_id}
    路径参数:
        - dataset_id: str - 数据集ID
    返回值:
        - SuccessResponse 包含 message
    异常:
        - 404: 数据集不存在
        - 403: 无权删除该数据集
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

    # 执行删除操作（同时删除关联的文件）
    DatasetService.delete_dataset(db, dataset_id)
    return SuccessResponse(message="Dataset deleted successfully")


@router.get("/{dataset_id}/preview", response_model=SuccessResponse)
def get_dataset_preview(
        dataset_id: str,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    预览指定数据集的前N行数据

    HTTP 方法: GET
    路径: /datasets/{dataset_id}/preview
    路径参数:
        - dataset_id: str - 数据集ID
    查询参数:
        - limit: int - 预览行数，默认 100
    返回值:
        - SuccessResponse 包含 data（columns: 列名列表, data: 行数据列表）
    异常:
        - 404: 数据集或数据文件不存在
        - 400: 不支持的文件类型
        - 500: 读取数据文件失败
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

    try:
        # 检查数据文件是否存在
        if not dataset.file_path or not os.path.exists(dataset.file_path):
            raise HTTPException(status_code=404, detail="Data file not found")

        # 根据文件类型读取数据（仅读取前 limit 行）
        df = None
        if dataset.file_type in ["csv", "tsv", "txt"]:
            df = pd.read_csv(dataset.file_path, nrows=limit)
        elif dataset.file_type in ["xlsx", "xls"]:
            df = pd.read_excel(dataset.file_path, nrows=limit)

        if df is None:
            raise HTTPException(status_code=400, detail="Unsupported file type")

        # 返回列名列表和行数据（以字典列表形式）
        return SuccessResponse(data={
            "columns": df.columns.tolist(),
            "data": df.head(limit).to_dict(orient="records")
        })
    except HTTPException:
        # 重新抛出已处理的 HTTP 异常
        raise
    except Exception as e:
        # 捕获其他异常并返回500错误
        raise HTTPException(status_code=500, detail=f"Failed to read dataset: {str(e)}")
