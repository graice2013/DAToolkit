"""
项目管理 API（Projects API）

本模块提供项目资源的 REST 接口，支持项目的增删改查操作。
所有接口均以 /projects 为路由前缀，且需要用户认证。

接口列表：
- GET    /projects          - 获取当前用户的项目列表
- GET    /projects/{id}     - 获取指定项目详情
- POST   /projects          - 创建新项目
- PUT    /projects/{id}     - 更新指定项目
- DELETE /projects/{id}     - 删除指定项目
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

# 创建项目路由器，所有路由以 /projects 为前缀，标签为 "Projects"
router = APIRouter(prefix="/projects", tags=["Projects"])


@router.get("", response_model=SuccessResponse)
def list_projects(
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取当前用户的项目列表

    HTTP 方法: GET
    路径: /projects
    查询参数:
        - skip: int  - 分页偏移量，默认 0
        - limit: int - 每页最大数量，默认 100
    返回值:
        - SuccessResponse 包含 data（items: 项目列表, total: 总数）
    依赖:
        - 需要有效的访问令牌
    """
    # 根据用户ID查询其所属项目，支持分页
    projects = ProjectService.get_project_by_user(db, current_user.id, skip, limit)
    return SuccessResponse(
        data={
            "items": [ProjectResponse.model_validate(p).model_dump() for p in projects],
            "total": len(projects)
        }
    )


@router.get("/{project_id}", response_model=SuccessResponse)
def get_project(
        project_id: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    获取指定项目详情

    HTTP 方法: GET
    路径: /projects/{project_id}
    路径参数:
        - project_id: str - 项目ID
    返回值:
        - SuccessResponse 包含 data（项目详情 ProjectResponse）
    异常:
        - 404: 项目不存在
        - 403: 无权访问该项目（非项目所有者）
    依赖:
        - 需要有效的访问令牌
    """
    # 根据ID查询项目
    project = ProjectService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    # 验证当前用户是否为项目所有者
    if project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    return SuccessResponse(data=ProjectResponse.model_validate(project).model_dump())


@router.post("", response_model=SuccessResponse)
def create_project(
        project_data: ProjectCreate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    创建新项目

    HTTP 方法: POST
    路径: /projects
    请求体参数（ProjectCreate）:
        - name: str        - 项目名称（必填）
        - description: str - 项目描述（可选）
    返回值:
        - SuccessResponse 包含 message 和 data（项目详情 ProjectResponse）
    依赖:
        - 需要有效的访问令牌
    """
    # 创建项目并关联到当前用户
    project = ProjectService.create_project(db, project_data, current_user.id)
    return SuccessResponse(
        message="Project created successfully",
        data=ProjectResponse.model_validate(project).model_dump()
    )


@router.put("/{project_id}", response_model=SuccessResponse)
def update_project(
        project_id: str,
        project_data: ProjectUpdate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    更新指定项目

    HTTP 方法: PUT
    路径: /projects/{project_id}
    路径参数:
        - project_id: str - 项目ID
    请求体参数（ProjectUpdate）:
        - name: str        - 项目名称（可选）
        - description: str - 项目描述（可选）
    返回值:
        - SuccessResponse 包含 message 和 data（更新后的项目详情）
    异常:
        - 403: 无权修改该项目
        - 404: 项目不存在
    依赖:
        - 需要有效的访问令牌
    """
    # 验证当前用户是否为项目所有者
    if not ProjectService.is_project_owner(db, project_id, current_user.id):
        raise HTTPException(status_code=403, detail="Not authorized")

    # 执行更新操作
    project = ProjectService.update_project(db, project_id, project_data)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return SuccessResponse(
        message="Project updated successfully",
        data=ProjectResponse.model_validate(project).model_dump()
    )


@router.delete("/{project_id}", response_model=SuccessResponse)
def delete_project(
        project_id: str,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """
    删除指定项目

    HTTP 方法: DELETE
    路径: /projects/{project_id}
    路径参数:
        - project_id: str - 项目ID
    返回值:
        - SuccessResponse 包含 message
    异常:
        - 403: 无权删除该项目
        - 404: 项目不存在
    依赖:
        - 需要有效的访问令牌
    """
    # 验证当前用户是否为项目所有者
    if not ProjectService.is_project_owner(db, project_id, current_user.id):
        raise HTTPException(status_code=403, detail="Not authorized")

    # 执行删除操作
    success = ProjectService.delete_project(db, project_id)
    if not success:
        raise HTTPException(status_code=404, detail="Project not found")

    return SuccessResponse(message="Project deleted successfully")
