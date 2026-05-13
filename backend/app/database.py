"""
数据库配置模块

本模块负责 SQLAlchemy 数据库引擎的创建、会话管理和数据库初始化。
支持 SQLite（开发环境）和 PostgreSQL（生产环境）两种数据库。

使用方式:
    # 获取数据库会话（在 FastAPI 路由中通过依赖注入）
    @app.get("/items")
    def get_items(db: Session = Depends(get_db)):
        ...

    # 初始化数据库（应用启动时调用）
    init_db()
"""

from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

# ==================== 数据库引擎创建 ====================
# 根据数据库类型使用不同的连接参数
if "sqlite" in settings.database_url:
    # SQLite 配置：禁用 check_same_thread 以允许多线程访问
    engine = create_engine(
        settings.database_url,
        connect_args={"check_same_thread": False},
    )
else:
    # PostgreSQL/MySQL 等配置：启用连接池预检和连接池管理
    engine = create_engine(
        settings.database_url,
        pool_pre_ping=True,   # 每次从连接池取出连接时先发送测试查询，确保连接有效
        pool_size=10,          # 连接池中保持的活跃连接数
        max_overflow=20,       # 连接池满时允许额外创建的最大连接数
    )

# ==================== 会话工厂 ====================
# 创建数据库会话类，autocommit=False 表示需要手动提交事务
# autoflush=False 表示不会在查询前自动刷新未提交的更改
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ==================== ORM 基类 ====================
# 所有 ORM 模型都将继承此基类
Base = declarative_base()


def get_db() -> Generator:
    """
    获取数据库会话的依赖注入函数

    用于 FastAPI 路由的依赖注入，自动管理数据库会话的生命周期。
    请求开始时创建会话，请求结束后自动关闭会话。

    Yields:
        Session: SQLAlchemy 数据库会话对象

    示例:
        @app.get("/users")
        def list_users(db: Session = Depends(get_db)):
            users = db.query(User).all()
            return users
    """
    try:
        db = SessionLocal()  # 创建新的数据库会话
        yield db             # 将会话提供给路由处理函数使用
    finally:
        db.close()           # 无论是否发生异常，都确保关闭会话


def init_db() -> None:
    """
    初始化数据库

    根据所有已注册的 ORM 模型，在数据库中创建对应的表结构。
    如果表已存在则不会重复创建。

    注意: 此函数采用延迟导入 models 模块，避免循环导入问题。

    Returns:
        None
    """
    from app import models  # 延迟导入，确保所有模型类已注册到 Base.metadata
    Base.metadata.create_all(bind=engine)  # 根据模型定义创建所有表
