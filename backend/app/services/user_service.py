"""
用户服务模块（User Service）

本模块提供了用户管理相关的业务逻辑，包括：
    - 用户查询（按ID、用户名、邮箱查询）
    - 用户创建与注册
    - 用户信息更新
    - 用户身份认证（用户名+密码验证）
    - 用户停用（软删除）

依赖：
    - SQLAlchemy ORM 用于数据库操作
    - app.models.user.User 用户数据模型
    - app.schemas.user 用户相关的 Pydantic 模式
    - app.core.security 密码哈希与验证工具
"""

from typing import Optional
from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash, verify_password
from app.core import logger


class UserService:
    """
    用户服务类

    提供用户全生命周期管理的静态方法集合，所有方法均为静态方法，
    不维护实例状态，通过 SQLAlchemy Session 与数据库交互。
    """

    @staticmethod
    def get_user_by_id(db: Session, user_id: str) -> Optional[User]:
        """
        根据用户ID查询用户。

        Args:
            db: SQLAlchemy 数据库会话。
            user_id: 要查询的用户唯一标识符（UUID字符串）。

        Returns:
            找到的用户对象，若不存在则返回 None。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_user_by_username(db: Session, username: str) -> Optional[User]:
        """
        根据用户名查询用户。

        Args:
            db: SQLAlchemy 数据库会话。
            username: 要查询的用户名。

        Returns:
            找到的用户对象，若不存在则返回 None。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        return db.query(User).filter(User.username == username).first()

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> Optional[User]:
        """
        根据邮箱地址查询用户。

        Args:
            db: SQLAlchemy 数据库会话。
            email: 要查询的邮箱地址。

        Returns:
            找到的用户对象，若不存在则返回 None。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def create_user(db: Session, user_data: UserCreate) -> User:
        """
        创建新用户。

        将用户数据写入数据库，密码使用 bcrypt 哈希处理后存储，
        不会以明文形式保存密码。

        Args:
            db: SQLAlchemy 数据库会话。
            user_data: 用户创建数据（Pydantic 模式），包含
                       username、email、password、full_name 等字段。

        Returns:
            新创建的用户对象（已包含数据库生成的 id 和时间戳）。

        Raises:
            sqlalchemy.exc.IntegrityError: 当用户名或邮箱已存在时抛出。
        """
        # 创建用户 ORM 对象，密码经过哈希处理
        db_user = User(
            username=user_data.username,
            email=user_data.email,
            password_hash=get_password_hash(user_data.password),  # 对密码进行哈希加密
            full_name=user_data.full_name,
        )
        db.add(db_user)       # 添加到会话
        db.commit()           # 提交事务，写入数据库
        db.refresh(db_user)   # 刷新对象，获取数据库生成的字段（如 id、created_at）
        logger.info(f"User created: {db_user.username}")  # 记录用户创建日志
        return db_user

    @staticmethod
    def update_user(db: Session, user_id: str, user_data: UserUpdate) -> Optional[User]:
        """
        更新用户信息。

        仅更新用户实际提供的字段（exclude_unset=True），未提供的字段保持不变。

        Args:
            db: SQLAlchemy 数据库会话。
            user_id: 要更新的用户唯一标识符。
            user_data: 用户更新数据（Pydantic 模式），仅包含需要更新的字段。

        Returns:
            更新后的用户对象，若用户不存在则返回 None。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        user = UserService.get_user_by_id(db, user_id)
        if not user:
            return None
        # 仅提取用户实际设置了值的字段，忽略未设置的字段
        update_data = user_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)  # 逐字段更新
        db.commit()
        db.refresh(user)
        logger.info(f"User updated: {user.username}")
        return user

    @staticmethod
    def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
        """
        用户身份认证。

        先根据用户名查找用户，再验证密码是否匹配。
        认证失败（用户不存在或密码错误）均返回 None，不暴露具体原因。

        Args:
            db: SQLAlchemy 数据库会话。
            username: 用户名。
            password: 待验证的明文密码。

        Returns:
            认证成功的用户对象，认证失败返回 None。

        Raises:
            无显式异常。
        """
        user = UserService.get_user_by_username(db, username)
        if not user:
            return None  # 用户不存在
        if not verify_password(password, user.password_hash):
            return None  # 密码不匹配
        return user  # 认证通过

    @staticmethod
    def deactivate_user(db: Session, user_id: str) -> Optional[User]:
        """
        停用用户（软删除）。

        将用户的 is_active 标志设为 False，用户不会被物理删除，
        但无法再进行登录等操作。

        Args:
            db: SQLAlchemy 数据库会话。
            user_id: 要停用的用户唯一标识符。

        Returns:
            停用后的用户对象，若用户不存在则返回 None。

        Raises:
            无显式异常，数据库错误由 SQLAlchemy 抛出。
        """
        user = UserService.get_user_by_id(db, user_id)
        if user:
            user.is_active = False  # 标记为停用状态
            db.commit()
            db.refresh(user)
            logger.info(f"User deactivated: {user.username}")
        return user
