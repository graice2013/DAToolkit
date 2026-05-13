"""
数据集管理 API 模块 (v1)

提供数据集资源的 REST 接口：
- 获取数据集列表
- 获取数据集详情
- 上传数据集文件
- 更新数据集
- 删除数据集
- 预览数据集
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session

import pandas as pd
import os
import uuid

from app.database import get_db
from app.config import settings
from app.schemas.dataset import DatasetCreate, DatasetUpdate, DatasetResponse
from app.schemas.common import SuccessResponse
from app.services.dataset_service import DatasetService
from app.services.project_service import ProjectService
from app.models.user import User
from app.api.deps import get_current_user

router = APIRouter()


@router.get("", response_model=SuccessResponse, summary="获取数据集列表")
def list_datasets(
    project_id: str = None,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取指定项目下的数据集列表
    
    - **project_id**: 项目ID
    - **skip**: 分页偏移量，默认 0
    - **limit**: 每页最大数量，默认 100
    """
    if project_id:
        if not ProjectService.is_project_owner(db, project_id, current_user.id):
            raise HTTPException(status_code=403, detail="Not authorized")
        datasets = DatasetService.get_datasets_by_project(db, project_id, skip, limit)
    else:
        datasets = []

    return SuccessResponse(
        data={
            "items": [DatasetResponse.model_validate(d).model_dump() for d in datasets],
            "total": len(datasets)
        }
    )


@router.get("/{dataset_id}", response_model=SuccessResponse, summary="获取数据集详情")
def get_dataset(
    dataset_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取指定数据集的详细信息
    
    - **dataset_id**: 数据集ID
    """
    dataset = DatasetService.get_dataset_by_id(db, dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    return SuccessResponse(data=DatasetResponse.model_validate(dataset).model_dump())


@router.post("/upload", response_model=SuccessResponse, summary="上传数据集")
async def upload_dataset(
    file: UploadFile = File(...),
    project_id: str = Form(...),
    name: str = Form(None),
    description: str = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    上传数据集文件（支持 CSV、Excel 等格式）
    
    - **file**: 数据文件
    - **project_id**: 所属项目ID
    - **name**: 数据集名称（可选，默认使用文件名）
    - **description**: 数据集描述（可选）
    """
    if not ProjectService.is_project_owner(db, project_id, current_user.id):
        raise HTTPException(status_code=403, detail="Not authorized")

    upload_dir = os.path.join(settings.upload_dir, project_id)
    os.makedirs(upload_dir, exist_ok=True)

    file_ext = file.filename.split(".")[-1].lower() if "." in file.filename else "csv"
    file_name = f"{uuid.uuid4()}.{file_ext}"
    file_path = os.path.join(upload_dir, file_name)

    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    dataset_data = DatasetCreate(
        name=name or file.filename,
        description=description,
        project_id=project_id
    )
    dataset = DatasetService.create_dataset(db, dataset_data, file_path, file_ext)

    # 解析文件元数据
    try:
        df = None
        if file_ext in ["csv", "tsv", "txt"]:
            df = pd.read_csv(file_path, nrows=1000)
        elif file_ext in ["xlsx", "xls"]:
            df = pd.read_excel(file_path, nrows=1000)

        if df is not None and not df.empty:
            column_info = []
            for col in df.columns:
                col_type = str(df[col].dtype)
                column_info.append({
                    "name": col,
                    "type": col_type,
                    "null_count": int(df[col].isnull().sum()),
                    "is_numeric": col_type in ["int64", "float64"]
                })

            dataset = DatasetService.update_dataset_metadata(db, dataset.id, {
                "row_count": len(df),
                "column_count": len(df.columns),
                "column_info": column_info,
                "status": "ready"
            })
    except Exception as e:
        dataset = DatasetService.update_dataset_metadata(db, dataset.id, {
            "status": "error",
            "error_message": str(e)
        })

    return SuccessResponse(
        message="Dataset uploaded successfully",
        data=DatasetResponse.model_validate(dataset).model_dump()
    )


@router.put("/{dataset_id}", response_model=SuccessResponse, summary="更新数据集")
def update_dataset(
    dataset_id: str,
    dataset_data: DatasetUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    更新指定数据集信息
    
    - **dataset_id**: 数据集ID
    - **name**: 数据集名称（可选）
    - **description**: 数据集描述（可选）
    """
    dataset = DatasetService.get_dataset_by_id(db, dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    updated = DatasetService.update_dataset(db, dataset_id, dataset_data)
    return SuccessResponse(
        message="Dataset updated successfully",
        data=DatasetResponse.model_validate(updated).model_dump()
    )


@router.delete("/{dataset_id}", response_model=SuccessResponse, summary="删除数据集")
def delete_dataset(
    dataset_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    删除指定数据集
    
    - **dataset_id**: 数据集ID
    """
    dataset = DatasetService.get_dataset_by_id(db, dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    DatasetService.delete_dataset(db, dataset_id)
    return SuccessResponse(message="Dataset deleted successfully")


@router.get("/{dataset_id}/preview", response_model=SuccessResponse, summary="预览数据集")
def get_dataset_preview(
    dataset_id: str,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    预览指定数据集的前N行数据
    
    - **dataset_id**: 数据集ID
    - **limit**: 预览行数，默认 100
    """
    dataset = DatasetService.get_dataset_by_id(db, dataset_id)
    if not dataset:
        raise HTTPException(status_code=404, detail="Dataset not found")

    project = ProjectService.get_project_by_id(db, dataset.project_id)
    if project and project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    try:
        if not dataset.file_path or not os.path.exists(dataset.file_path):
            raise HTTPException(status_code=404, detail="Data file not found")

        df = None
        if dataset.file_type in ["csv", "tsv", "txt"]:
            df = pd.read_csv(dataset.file_path, nrows=limit)
        elif dataset.file_type in ["xlsx", "xls"]:
            df = pd.read_excel(dataset.file_path, nrows=limit)

        if df is None:
            raise HTTPException(status_code=400, detail="Unsupported file type")

        return SuccessResponse(data={
            "columns": df.columns.tolist(),
            "data": df.head(limit).to_dict(orient="records")
        })
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read dataset: {str(e)}")
