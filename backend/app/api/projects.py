"""
Projects API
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

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.get("", response_model=SuccessResponse)
def list_projects(
        skip: int = 0,
        limit: int = 100,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """List User Projects"""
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
    """Get Project by ID"""
    project = ProjectService.get_project_by_id(db, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    if project.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    return SuccessResponse(data=ProjectResponse.model_validate(project).model_dump())


@router.post("", response_model=SuccessResponse)
def create_project(
        project_data: ProjectCreate,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
):
    """Create New Project"""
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
    """Update Project"""
    if not ProjectService.is_project_owner(db, project_id, current_user.id):
        raise HTTPException(status_code=403, detail="Not authorized")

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
    """Delete Project"""
    if not ProjectService.is_project_owner(db, project_id, current_user.id):
        raise HTTPException(status_code=403, detail="Not authorized")

    success = ProjectService.delete_project(db, project_id)
    if not success:
        raise HTTPException(status_code=404, detail="Project not found")

    return SuccessResponse(message="Project deleted successfully")
