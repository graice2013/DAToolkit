"""
API 依赖注入模块（API Dependencies）

本模块提供 API 路由中常用的依赖注入函数，用于向后兼容。
实际的依赖函数实现已迁移至 app.core.dependencies 模块。

当前导出的依赖：
- get_current_user: 获取当前已认证用户（从 JWT 令牌中解析）
- get_optional_user: 获取可选的当前用户（未认证时不报错，返回 None）

使用方式：
    from app.api.deps import get_current_user

    @router.get("/protected")
    def protected_route(current_user: User = Depends(get_current_user)):
        ...
"""

# 从核心依赖模块导入，保持向后兼容
from app.core.dependencies import get_current_user, get_optional_user

# 定义公开接口
__all__ = ["get_current_user", "get_optional_user"]
