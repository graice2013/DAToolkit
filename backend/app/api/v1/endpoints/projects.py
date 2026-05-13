"""
项目管理 API 模块 (v1)

提供项目资源的 REST 接口：
- 获取项目列表
- 获取项目详情
- 创建项目
- 更新项目
- 删除项目
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse
from app.schemas.common import SuccessResponse
from app.services.project_service import ProjectService
from app.models.user import User
from app.api.deps import get_current_user

router = APIRouter()


@router.get("", response_model=SuccessResponse, summary="获取项目列表")
def list_projects(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取当前用户的项目列表
    
    - **skip**: 分页偏移量，默认 0
    - **limit**: 每页最大数量，默认 100
    """
    projects = ProjectService.get_project_by_user(db, current_user.id, skip, limit)
    return SuccessResponse(
        data={
            "items": [ProjectResponse.model_validate(p).model_dump() for p in projects],
            "total": len(projects)
        }
    )


@router.get("/{project_id}", response_model=SuccessResponse, summary="获取项目详情")
def get_project(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    获取指定项目的详细信息
    
    - **project_id**: 项目ID
    """
    project = ProjectService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    if project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    return SuccessResponse(data=ProjectResponse.model_validate(project).model_dump())


@router.post("", response_model=SuccessResponse, summary="创建项目")
def create_project(
    project_data: ProjectCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    创建新项目
    
    - **name**: 项目名称（必填）
    - **description**: 项目描述（可选）
    """
    project = ProjectService.create_project(db, project_data, current_user.id)
    return SuccessResponse(
        message="Project created successfully",
        data=ProjectResponse.model_validate(project).model_dump()
    )


@router.put("/{project_id}", response_model=SuccessResponse, summary="更新项目")
def update_project(
    project_id: str,
    project_data: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    更新指定项目
    
    - **project_id**: 项目ID
    - **name**: 项目名称（可选）
    - **description**: 项目描述（可选）
    """
    if not ProjectService.is_project_owner(db, project_id, current_user.id):
        raise HTTPException(status_code=403, detail="Not authorized")

    project = ProjectService.update_project(db, project_id, project_data)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return SuccessResponse(
        message="Project updated successfully",
        data=ProjectResponse.model_validate(project).model_dump()
    )


@router.delete("/{project_id}", response_model=SuccessResponse, summary="删除项目")
def delete_project(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    删除指定项目
    
    - **project_id**: 项目ID
    """
    if not ProjectService.is_project_owner(db, project_id, current_user.id):
        raise HTTPException(status_code=403, detail="Not authorized")

    success = ProjectService.delete_project(db, project_id)
    if not success:
        raise HTTPException(status_code=404, detail="Project not found")

    return SuccessResponse(message="Project deleted successfully")
