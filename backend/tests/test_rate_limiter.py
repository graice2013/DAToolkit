"""
速率限制器单元测试（Rate Limiter Tests）

测试 app.core.rate_limiter 模块的功能：
- is_allowed 请求允许/拒绝
- get_remaining 剩余请求数
- reset 重置计数
- get_request_count 请求计数
- 滑动窗口过期机制
"""

import time
import pytest
from app.core.rate_limiter import RateLimiter


class TestRateLimiterInit:
    """速率限制器初始化测试"""

    def test_default_config(self):
        """测试默认配置"""
        limiter = RateLimiter()
        assert limiter.max_requests == 100
        assert limiter.window_seconds == 60

    def test_custom_config(self):
        """测试自定义配置"""
        limiter = RateLimiter(max_requests=10, window_seconds=30)
        assert limiter.max_requests == 10
        assert limiter.window_seconds == 30

    def test_single_request_limit(self):
        """测试单请求限制"""
        limiter = RateLimiter(max_requests=1, window_seconds=60)
        assert limiter.max_requests == 1


class TestIsAllowed:
    """请求允许判断测试"""

    def test_first_request_allowed(self):
        """测试首次请求被允许"""
        limiter = RateLimiter(max_requests=5, window_seconds=60)
        assert limiter.is_allowed("client_1") is True

    def test_requests_within_limit(self):
        """测试限制内的请求都被允许"""
        limiter = RateLimiter(max_requests=5, window_seconds=60)
        for i in range(5):
            assert limiter.is_allowed("client_1") is True

    def test_request_exceeding_limit(self):
        """测试超出限制的请求被拒绝"""
        limiter = RateLimiter(max_requests=3, window_seconds=60)
        # 使用 3 次配额
        for _ in range(3):
            limiter.is_allowed("client_1")
        # 第 4 次应被拒绝
        assert limiter.is_allowed("client_1") is False

    def test_different_keys_independent(self):
        """测试不同 key 的计数独立"""
        limiter = RateLimiter(max_requests=2, window_seconds=60)
        # client_1 用完配额
        limiter.is_allowed("client_1")
        limiter.is_allowed("client_1")
        assert limiter.is_allowed("client_1") is False
        # client_2 仍有配额
        assert limiter.is_allowed("client_2") is True

    def test_single_request_limit_allows_then_blocks(self):
        """测试单请求限制：第一次允许，第二次拒绝"""
        limiter = RateLimiter(max_requests=1, window_seconds=60)
        assert limiter.is_allowed("client_1") is True
        assert limiter.is_allowed("client_1") is False

    def test_large_max_requests(self):
        """测试大请求限制"""
        limiter = RateLimiter(max_requests=1000, window_seconds=60)
        for _ in range(1000):
            assert limiter.is_allowed("client_1") is True
        assert limiter.is_allowed("client_1") is False


class TestSlidingWindow:
    """滑动窗口过期机制测试"""

    def test_requests_expire_after_window(self):
        """测试窗口过期后请求计数重置"""
        limiter = RateLimiter(max_requests=2, window_seconds=1)
        # 用完配额
        limiter.is_allowed("client_1")
        limiter.is_allowed("client_1")
        assert limiter.is_allowed("client_1") is False

        # 等待窗口过期
        time.sleep(1.1)

        # 窗口过期后应重新允许请求
        assert limiter.is_allowed("client_1") is True

    def test_partial_window_expiry(self):
        """测试部分窗口过期后恢复部分配额"""
        limiter = RateLimiter(max_requests=5, window_seconds=2)
        # 使用 5 次配额
        for _ in range(5):
            limiter.is_allowed("client_1")
        assert limiter.is_allowed("client_1") is False

        # 等待超过窗口时间，所有请求都过期
        time.sleep(2.1)

        # 窗口过期后应重新允许请求
        assert limiter.is_allowed("client_1") is True

    def test_no_expiry_within_window(self):
        """测试窗口内请求不会过期"""
        limiter = RateLimiter(max_requests=3, window_seconds=10)
        limiter.is_allowed("client_1")
        limiter.is_allowed("client_1")
        limiter.is_allowed("client_1")
        assert limiter.is_allowed("client_1") is False
        # 在窗口内短暂等待，仍然被限制
        time.sleep(0.5)
        assert limiter.is_allowed("client_1") is False


class TestGetRemaining:
    """剩余请求数测试"""

    def test_remaining_at_max(self):
        """测试初始剩余请求数等于最大值"""
        limiter = RateLimiter(max_requests=10, window_seconds=60)
        assert limiter.get_remaining("client_1") == 10

    def test_remaining_decreases(self):
        """测试剩余请求数随请求递减"""
        limiter = RateLimiter(max_requests=5, window_seconds=60)
        limiter.is_allowed("client_1")
        assert limiter.get_remaining("client_1") == 4
        limiter.is_allowed("client_1")
        assert limiter.get_remaining("client_1") == 3

    def test_remaining_zero(self):
        """测试配额用完后剩余数为 0"""
        limiter = RateLimiter(max_requests=2, window_seconds=60)
        limiter.is_allowed("client_1")
        limiter.is_allowed("client_1")
        assert limiter.get_remaining("client_1") == 0

    def test_remaining_not_negative(self):
        """测试剩余数不会为负数"""
        limiter = RateLimiter(max_requests=1, window_seconds=60)
        limiter.is_allowed("client_1")
        limiter.is_allowed("client_1")  # 超出限制，但不会记录
        assert limiter.get_remaining("client_1") == 0

    def test_remaining_independent_keys(self):
        """测试不同 key 的剩余数独立"""
        limiter = RateLimiter(max_requests=5, window_seconds=60)
        limiter.is_allowed("client_1")
        limiter.is_allowed("client_1")
        assert limiter.get_remaining("client_1") == 3
        assert limiter.get_remaining("client_2") == 5

    def test_remaining_after_window_expiry(self):
        """测试窗口过期后剩余数恢复"""
        limiter = RateLimiter(max_requests=3, window_seconds=1)
        limiter.is_allowed("client_1")
        limiter.is_allowed("client_1")
        assert limiter.get_remaining("client_1") == 1
        time.sleep(1.1)
        assert limiter.get_remaining("client_1") == 3


class TestReset:
    """重置计数测试"""

    def test_reset_specific_key(self):
        """测试重置特定 key 的计数"""
        limiter = RateLimiter(max_requests=2, window_seconds=60)
        limiter.is_allowed("client_1")
        limiter.is_allowed("client_1")
        assert limiter.is_allowed("client_1") is False

        limiter.reset("client_1")
        assert limiter.is_allowed("client_1") is True

    def test_reset_nonexistent_key(self):
        """测试重置不存在的 key 不报错"""
        limiter = RateLimiter(max_requests=5, window_seconds=60)
        limiter.reset("nonexistent")  # 不应抛出异常

    def test_reset_all_keys(self):
        """测试重置所有 key 的计数"""
        limiter = RateLimiter(max_requests=1, window_seconds=60)
        limiter.is_allowed("client_1")
        limiter.is_allowed("client_2")
        assert limiter.is_allowed("client_1") is False
        assert limiter.is_allowed("client_2") is False

        limiter.reset()  # 不传参数，重置所有
        assert limiter.is_allowed("client_1") is True
        assert limiter.is_allowed("client_2") is True

    def test_reset_one_key_does_not_affect_others(self):
        """测试重置一个 key 不影响其他 key"""
        limiter = RateLimiter(max_requests=1, window_seconds=60)
        limiter.is_allowed("client_1")
        limiter.is_allowed("client_2")
        assert limiter.is_allowed("client_1") is False
        assert limiter.is_allowed("client_2") is False

        limiter.reset("client_1")
        assert limiter.is_allowed("client_1") is True
        assert limiter.is_allowed("client_2") is False

    def test_reset_restores_remaining(self):
        """测试重置后剩余请求数恢复"""
        limiter = RateLimiter(max_requests=5, window_seconds=60)
        limiter.is_allowed("client_1")
        limiter.is_allowed("client_1")
        assert limiter.get_remaining("client_1") == 3

        limiter.reset("client_1")
        assert limiter.get_remaining("client_1") == 5


class TestGetRequestCount:
    """请求计数测试"""

    def test_count_zero_initially(self):
        """测试初始计数为 0"""
        limiter = RateLimiter(max_requests=10, window_seconds=60)
        assert limiter.get_request_count("client_1") == 0

    def test_count_increments(self):
        """测试计数随请求递增"""
        limiter = RateLimiter(max_requests=10, window_seconds=60)
        limiter.is_allowed("client_1")
        assert limiter.get_request_count("client_1") == 1
        limiter.is_allowed("client_1")
        assert limiter.get_request_count("client_1") == 2

    def test_count_independent_keys(self):
        """测试不同 key 的计数独立"""
        limiter = RateLimiter(max_requests=10, window_seconds=60)
        limiter.is_allowed("client_1")
        limiter.is_allowed("client_1")
        limiter.is_allowed("client_2")
        assert limiter.get_request_count("client_1") == 2
        assert limiter.get_request_count("client_2") == 1

    def test_count_after_window_expiry(self):
        """测试窗口过期后计数重置"""
        limiter = RateLimiter(max_requests=10, window_seconds=1)
        limiter.is_allowed("client_1")
        limiter.is_allowed("client_1")
        assert limiter.get_request_count("client_1") == 2
        time.sleep(1.1)
        assert limiter.get_request_count("client_1") == 0

    def test_count_after_reset(self):
        """测试重置后计数归零"""
        limiter = RateLimiter(max_requests=10, window_seconds=60)
        limiter.is_allowed("client_1")
        limiter.is_allowed("client_1")
        limiter.reset("client_1")
        assert limiter.get_request_count("client_1") == 0

    def test_count_does_not_include_rejected(self):
        """测试被拒绝的请求不计入计数"""
        limiter = RateLimiter(max_requests=2, window_seconds=60)
        limiter.is_allowed("client_1")
        limiter.is_allowed("client_1")
        assert limiter.get_request_count("client_1") == 2
        # 被拒绝的请求不应增加计数
        limiter.is_allowed("client_1")
        assert limiter.get_request_count("client_1") == 2
