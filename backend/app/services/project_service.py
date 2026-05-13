"""
项目服务模块（Project Service）

本模块提供了项目管理相关的业务逻辑，包括：
    - 项目查询（按ID查询、按用户查询项目列表）
    - 项目创建
    - 项目信息更新
    - 项目删除
    - 项目权限验证（判断用户是否为项目所有者）

依赖：
    - SQLAlchemy ORM 用于数据库操作
    - app.models.project.Project 项目数据模型
    - app.schemas.project 项目相关的 Pydantic 模式
"""

from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.project import Project
from app.schemas.project import ProjectCreate, ProjectUpdate


class ProjectService:
    """
    项目服务类

    提供项目 CRUD 操作和权限验证的静态方法集合。
    每个项目归属于一个用户（通过 user_id 关联）。
    """

    @staticmethod
    def get_project_by_id(db: Session, project_id: str) -> Optional[Project]:
        """
        根据项目ID查询项目。

        Args:
            db: SQLAlchemy 数据库会话。
            project_id: 项目唯一标识符（UUID字符串）。

        Returns:
            找到的项目对象，若不存在则返回 None。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        return db.query(Project).filter(Project.id == project_id).first()

    @staticmethod
    def get_project_by_user(db: Session, user_id: str, skip: int = 0, limit: int = 100) -> List[Project]:
        """
        查询指定用户的项目列表。

        支持分页查询，按创建时间排序返回。

        Args:
            db: SQLAlchemy 数据库会话。
            user_id: 用户唯一标识符。
            skip: 跳过的记录数（用于分页偏移），默认为 0。
            limit: 返回的最大记录数，默认为 100。

        Returns:
            该用户的项目列表，若没有项目则返回空列表。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        return db.query(Project).filter(Project.user_id == user_id).offset(skip).limit(limit).all()

    @staticmethod
    def create_project(db: Session, project_data: ProjectCreate, user_id: str) -> Project:
        """
        创建新项目。

        将项目数据写入数据库，并关联到指定用户。

        Args:
            db: SQLAlchemy 数据库会话。
            project_data: 项目创建数据（Pydantic 模式），包含
                          name、description 等字段。
            user_id: 项目所有者的用户ID。

        Returns:
            新创建的项目对象（已包含数据库生成的 id 和时间戳）。

        Raises:
            sqlalchemy.exc.IntegrityError: 当关联的用户不存在时可能抛出。
        """
        project = Project(**project_data.model_dump())  # 解包创建项目对象
        project.user_id = user_id  # 设置项目归属用户
        db.add(project)
        db.commit()
        db.refresh(project)
        return project

    @staticmethod
    def update_project(db: Session, project_id: str, project_data: ProjectUpdate) -> Optional[Project]:
        """
        更新项目信息。

        仅更新用户实际提供的字段，未提供的字段保持不变。

        Args:
            db: SQLAlchemy 数据库会话。
            project_id: 要更新的项目唯一标识符。
            project_data: 项目更新数据（Pydantic 模式），仅包含需要更新的字段。

        Returns:
            更新后的项目对象，若项目不存在则返回 None。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        project = ProjectService.get_project_by_id(db, project_id)
        if not project:
            return None
        # 仅提取用户实际设置了值的字段
        update_data = project_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(project, field, value)
        db.commit()
        db.refresh(project)
        return project

    @staticmethod
    def delete_project(db: Session, project_id: str) -> bool:
        """
        删除项目。

        物理删除，从数据库中永久移除项目记录。

        Args:
            db: SQLAlchemy 数据库会话。
            project_id: 要删除的项目唯一标识符。

        Returns:
            删除成功返回 True，项目不存在返回 False。

        Raises:
            sqlalchemy.exc.IntegrityError: 当项目下存在关联数据（如数据集、分析任务）时可能抛出。
        """
        project = ProjectService.get_project_by_id(db, project_id)
        if project:
            db.delete(project)  # 从会话中标记为删除
            db.commit()         # 提交事务，执行物理删除
            return True
        return False

    @staticmethod
    def is_project_owner(db: Session, project_id: str, user_id: str) -> bool:
        """
        判断用户是否为项目的所有者。

        用于权限验证，确保只有项目所有者才能执行修改/删除操作。

        Args:
            db: SQLAlchemy 数据库会话。
            project_id: 项目唯一标识符。
            user_id: 待验证的用户唯一标识符。

        Returns:
            若用户是项目所有者返回 True，否则返回 False（包括项目不存在的情况）。

        Raises:
            无显式异常。
        """
        project = ProjectService.get_project_by_id(db, project_id)
        if not project:
            return False
        return project.user_id == user_id  # 比较项目归属用户与当前用户
