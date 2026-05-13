"""
缓存模块（Cache Module）

本模块提供基于内存的缓存功能，支持 TTL（生存时间）自动过期。
适用于缓存 API 响应、计算结果等临时数据。

使用方式:
    from app.core.cache import cache

    # 设置缓存值（TTL 60 秒）
    cache.set("key", "value", ttl=60)

    # 获取缓存值
    value = cache.get("key")

    # 获取或设置（缓存未命中时自动调用工厂函数）
    value = cache.get_or_set("key", lambda: expensive_computation(), ttl=60)
"""

import time
import threading
from typing import Optional, Any, Callable


class CacheEntry:
    """缓存条目，存储值及其过期时间"""

    def __init__(self, value: Any, expires_at: float):
        self.value = value
        self.expires_at = expires_at

    @property
    def is_expired(self) -> bool:
        """检查缓存条目是否已过期"""
        return time.time() > self.expires_at


class Cache:
    """
    线程安全的内存缓存类。

    支持 TTL（生存时间）自动过期、手动删除和清空操作。
    """

    def __init__(self):
        self._store: dict[str, CacheEntry] = {}
        self._lock = threading.Lock()

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """
        设置缓存值。

        Args:
            key: 缓存键
            value: 缓存值
            ttl: 生存时间（秒），None 表示永不过期
        """
        with self._lock:
            if ttl is not None:
                expires_at = time.time() + ttl
            else:
                # 使用一个很大的时间表示永不过期
                expires_at = float("inf")
            self._store[key] = CacheEntry(value, expires_at)

    def get(self, key: str) -> Optional[Any]:
        """
        获取缓存值。

        如果键不存在或已过期，返回 None。

        Args:
            key: 缓存键

        Returns:
            缓存值，不存在或已过期返回 None
        """
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            if entry.is_expired:
                del self._store[key]
                return None
            return entry.value

    def delete(self, key: str) -> bool:
        """
        删除缓存值。

        Args:
            key: 缓存键

        Returns:
            删除成功返回 True，键不存在返回 False
        """
        with self._lock:
            if key in self._store:
                del self._store[key]
                return True
            return False

    def clear(self) -> None:
        """清空所有缓存"""
        with self._lock:
            self._store.clear()

    def get_or_set(self, key: str, factory: Callable[[], Any], ttl: Optional[int] = None) -> Any:
        """
        获取缓存值，如果不存在则调用工厂函数设置。

        Args:
            key: 缓存键
            factory: 缓存未命中时调用的工厂函数
            ttl: 生存时间（秒），None 表示永不过期

        Returns:
            缓存值或工厂函数的返回值
        """
        value = self.get(key)
        if value is not None:
            return value
        value = factory()
        self.set(key, value, ttl=ttl)
        return value

    def exists(self, key: str) -> bool:
        """
        检查缓存键是否存在且未过期。

        Args:
            key: 缓存键

        Returns:
            存在且未过期返回 True
        """
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return False
            if entry.is_expired:
                del self._store[key]
                return False
            return True

    def size(self) -> int:
        """
        获取当前缓存条目数量（包括已过期但未清理的条目）。

        Returns:
            缓存条目数量
        """
        with self._lock:
            return len(self._store)


# 全局缓存实例
cache = Cache()
