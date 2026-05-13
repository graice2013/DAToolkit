"""
速率限制器模块（Rate Limiter Module）

本模块提供基于滑动窗口的速率限制功能，用于防止 API 滥用。
支持按客户端 IP 或用户 ID 进行请求频率限制。

使用方式:
    from app.core.rate_limiter import RateLimiter

    limiter = RateLimiter(max_requests=10, window_seconds=60)

    if limiter.is_allowed("client_ip_123"):
        # 允许请求
        pass
    else:
        # 超出速率限制
        raise HTTPException(429, "Too many requests")
"""

import time
import threading
from typing import Optional


class RateLimiter:
    """
    滑动窗口速率限制器。

    在指定时间窗口内限制请求次数，支持按 key（如 IP 地址、用户 ID）分别计数。
    """

    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        """
        初始化速率限制器。

        Args:
            max_requests: 时间窗口内允许的最大请求数
            window_seconds: 时间窗口大小（秒）
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._requests: dict[str, list[float]] = {}
        self._lock = threading.Lock()

    def _cleanup_expired(self, key: str, current_time: float) -> None:
        """
        清理指定 key 的过期请求记录。

        Args:
            key: 客户端标识
            current_time: 当前时间戳
        """
        if key in self._requests:
            window_start = current_time - self.window_seconds
            self._requests[key] = [
                t for t in self._requests[key] if t > window_start
            ]
            # 如果清理后为空，删除该 key
            if not self._requests[key]:
                del self._requests[key]

    def is_allowed(self, key: str) -> bool:
        """
        检查指定 key 是否允许请求。

        如果在时间窗口内的请求数未达到上限，记录本次请求并返回 True。
        否则返回 False。

        Args:
            key: 客户端标识（如 IP 地址、用户 ID）

        Returns:
            允许请求返回 True，超出限制返回 False
        """
        current_time = time.time()

        with self._lock:
            self._cleanup_expired(key, current_time)

            if key not in self._requests:
                self._requests[key] = []

            if len(self._requests[key]) >= self.max_requests:
                return False

            self._requests[key].append(current_time)
            return True

    def get_remaining(self, key: str) -> int:
        """
        获取指定 key 在当前时间窗口内的剩余请求数。

        Args:
            key: 客户端标识

        Returns:
            剩余可请求数。如果 key 无记录，返回 max_requests。
        """
        current_time = time.time()

        with self._lock:
            self._cleanup_expired(key, current_time)

            if key not in self._requests:
                return self.max_requests

            return max(0, self.max_requests - len(self._requests[key]))

    def reset(self, key: Optional[str] = None) -> None:
        """
        重置速率限制计数。

        Args:
            key: 客户端标识。如果为 None，重置所有 key 的计数。
        """
        with self._lock:
            if key is None:
                self._requests.clear()
            elif key in self._requests:
                del self._requests[key]

    def get_request_count(self, key: str) -> int:
        """
        获取指定 key 在当前时间窗口内的请求计数。

        Args:
            key: 客户端标识

        Returns:
            当前时间窗口内的请求数
        """
        current_time = time.time()

        with self._lock:
            self._cleanup_expired(key, current_time)

            if key not in self._requests:
                return 0

            return len(self._requests[key])
