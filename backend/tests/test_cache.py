"""
缓存模块单元测试（Cache Tests）

测试 app.core.cache 模块的功能：
- set / get 基本读写
- TTL 过期机制
- delete 删除操作
- clear 清空操作
- get_or_set 缓存穿透保护
- exists 存在性检查
- size 大小统计
"""

import time
import pytest
from app.core.cache import Cache, CacheEntry


class TestCacheEntry:
    """缓存条目单元测试"""

    def test_entry_not_expired(self):
        """测试未过期的缓存条目"""
        entry = CacheEntry(value="test_value", expires_at=time.time() + 60)
        assert entry.is_expired is False

    def test_entry_expired(self):
        """测试已过期的缓存条目"""
        entry = CacheEntry(value="test_value", expires_at=time.time() - 1)
        assert entry.is_expired is True

    def test_entry_exactly_at_expiry(self):
        """测试恰好在过期时间点的缓存条目"""
        # is_expired 使用 > 比较，所以恰好在过期时间点不算过期
        # 由于 time.time() 精度问题，设置一个极小的余量
        entry = CacheEntry(value="test_value", expires_at=time.time() + 0.001)
        assert entry.is_expired is False


class TestCacheSetGet:
    """缓存设置和获取测试"""

    def test_set_and_get_string(self):
        """测试设置和获取字符串值"""
        c = Cache()
        c.set("key1", "value1")
        assert c.get("key1") == "value1"

    def test_set_and_get_integer(self):
        """测试设置和获取整数值"""
        c = Cache()
        c.set("counter", 42)
        assert c.get("counter") == 42

    def test_set_and_get_dict(self):
        """测试设置和获取字典值"""
        c = Cache()
        data = {"name": "test", "value": 123}
        c.set("data", data)
        assert c.get("data") == data

    def test_set_and_get_list(self):
        """测试设置和获取列表值"""
        c = Cache()
        items = [1, 2, 3, "four"]
        c.set("items", items)
        assert c.get("items") == items

    def test_set_and_get_none_value(self):
        """测试设置 None 值"""
        c = Cache()
        c.set("none_key", None)
        # get 返回 None 可能是因为值是 None 也可能是因为不存在
        # 通过 exists 确认键存在
        assert c.exists("none_key") is True

    def test_get_nonexistent_key(self):
        """测试获取不存在的键"""
        c = Cache()
        assert c.get("nonexistent") is None

    def test_set_overwrite(self):
        """测试覆盖已存在的键"""
        c = Cache()
        c.set("key", "old_value")
        c.set("key", "new_value")
        assert c.get("key") == "new_value"

    def test_set_without_ttl(self):
        """测试不设置 TTL（永不过期）"""
        c = Cache()
        c.set("permanent", "value")
        # 即使等待一小段时间，值仍然存在
        time.sleep(0.1)
        assert c.get("permanent") == "value"

    def test_multiple_keys(self):
        """测试多个键值对"""
        c = Cache()
        c.set("key1", "value1")
        c.set("key2", "value2")
        c.set("key3", "value3")
        assert c.get("key1") == "value1"
        assert c.get("key2") == "value2"
        assert c.get("key3") == "value3"


class TestCacheTTL:
    """缓存 TTL 过期测试"""

    def test_ttl_not_expired(self):
        """测试 TTL 未过期时可以获取值"""
        c = Cache()
        c.set("ttl_key", "value", ttl=10)
        assert c.get("ttl_key") == "value"

    def test_ttl_expired(self):
        """测试 TTL 过期后返回 None"""
        c = Cache()
        c.set("ttl_key", "value", ttl=1)
        time.sleep(1.1)
        assert c.get("ttl_key") is None

    def test_ttl_expired_key_removed(self):
        """测试 TTL 过期后键被自动清理"""
        c = Cache()
        c.set("ttl_key", "value", ttl=1)
        time.sleep(1.1)
        # 触发 get 以清理过期条目
        c.get("ttl_key")
        # 过期后键应被清理，size 应为 0
        assert c.size() == 0

    def test_ttl_zero_expires_immediately(self):
        """测试 TTL 为 0 时立即过期"""
        c = Cache()
        c.set("instant_key", "value", ttl=0)
        time.sleep(0.1)
        assert c.get("instant_key") is None

    def test_ttl_refresh_on_set(self):
        """测试重新设置同一键会刷新 TTL"""
        c = Cache()
        c.set("refresh_key", "value1", ttl=1)
        time.sleep(0.5)
        c.set("refresh_key", "value2", ttl=2)
        time.sleep(0.6)
        # 第一个 TTL 已过期，但第二个 TTL 仍然有效
        assert c.get("refresh_key") == "value2"


class TestCacheDelete:
    """缓存删除测试"""

    def test_delete_existing_key(self):
        """测试删除存在的键"""
        c = Cache()
        c.set("key", "value")
        assert c.delete("key") is True
        assert c.get("key") is None

    def test_delete_nonexistent_key(self):
        """测试删除不存在的键"""
        c = Cache()
        assert c.delete("nonexistent") is False

    def test_delete_returns_true_only_once(self):
        """测试删除同一键第二次返回 False"""
        c = Cache()
        c.set("key", "value")
        assert c.delete("key") is True
        assert c.delete("key") is False

    def test_delete_one_key_does_not_affect_others(self):
        """测试删除一个键不影响其他键"""
        c = Cache()
        c.set("key1", "value1")
        c.set("key2", "value2")
        c.delete("key1")
        assert c.get("key1") is None
        assert c.get("key2") == "value2"


class TestCacheClear:
    """缓存清空测试"""

    def test_clear_empty_cache(self):
        """测试清空空缓存"""
        c = Cache()
        c.clear()  # 不应抛出异常
        assert c.size() == 0

    def test_clear_non_empty_cache(self):
        """测试清空非空缓存"""
        c = Cache()
        c.set("key1", "value1")
        c.set("key2", "value2")
        c.set("key3", "value3")
        c.clear()
        assert c.size() == 0
        assert c.get("key1") is None
        assert c.get("key2") is None
        assert c.get("key3") is None

    def test_clear_then_set(self):
        """测试清空后可以继续设置新值"""
        c = Cache()
        c.set("key", "value")
        c.clear()
        c.set("new_key", "new_value")
        assert c.get("new_key") == "new_value"


class TestCacheGetOrSet:
    """缓存 get_or_set 测试"""

    def test_get_or_set_cache_hit(self):
        """测试缓存命中时直接返回值，不调用工厂函数"""
        c = Cache()
        c.set("key", "cached_value")
        factory_called = False

        def factory():
            nonlocal factory_called
            factory_called = True
            return "factory_value"

        result = c.get_or_set("key", factory)
        assert result == "cached_value"
        assert factory_called is False

    def test_get_or_set_cache_miss(self):
        """测试缓存未命中时调用工厂函数并缓存结果"""
        c = Cache()
        factory_called = False

        def factory():
            nonlocal factory_called
            factory_called = True
            return "factory_value"

        result = c.get_or_set("key", factory)
        assert result == "factory_value"
        assert factory_called is True
        # 结果应被缓存
        assert c.get("key") == "factory_value"

    def test_get_or_set_with_ttl(self):
        """测试 get_or_set 设置 TTL"""
        c = Cache()

        def factory():
            return "timed_value"

        result = c.get_or_set("key", factory, ttl=1)
        assert result == "timed_value"
        # TTL 过期后应重新调用工厂函数
        time.sleep(1.1)
        factory_call_count = 0

        def factory2():
            nonlocal factory_call_count
            factory_call_count += 1
            return "new_value"

        result = c.get_or_set("key", factory2, ttl=1)
        assert result == "new_value"
        assert factory_call_count == 1

    def test_get_or_set_factory_called_once(self):
        """测试多次调用 get_or_set 时工厂函数只调用一次"""
        c = Cache()
        call_count = 0

        def factory():
            nonlocal call_count
            call_count += 1
            return f"value_{call_count}"

        result1 = c.get_or_set("key", factory)
        result2 = c.get_or_set("key", factory)
        result3 = c.get_or_set("key", factory)
        assert result1 == result2 == result3 == "value_1"
        assert call_count == 1


class TestCacheExists:
    """缓存存在性检查测试"""

    def test_exists_true(self):
        """测试键存在时返回 True"""
        c = Cache()
        c.set("key", "value")
        assert c.exists("key") is True

    def test_exists_false(self):
        """测试键不存在时返回 False"""
        c = Cache()
        assert c.exists("nonexistent") is False

    def test_exists_expired_key(self):
        """测试过期键返回 False"""
        c = Cache()
        c.set("key", "value", ttl=1)
        time.sleep(1.1)
        assert c.exists("key") is False


class TestCacheSize:
    """缓存大小统计测试"""

    def test_size_empty(self):
        """测试空缓存大小为 0"""
        c = Cache()
        assert c.size() == 0

    def test_size_after_set(self):
        """测试设置值后大小增加"""
        c = Cache()
        c.set("key1", "value1")
        assert c.size() == 1
        c.set("key2", "value2")
        assert c.size() == 2

    def test_size_after_delete(self):
        """测试删除值后大小减少"""
        c = Cache()
        c.set("key1", "value1")
        c.set("key2", "value2")
        c.delete("key1")
        assert c.size() == 1

    def test_size_after_clear(self):
        """测试清空后大小为 0"""
        c = Cache()
        c.set("key1", "value1")
        c.set("key2", "value2")
        c.clear()
        assert c.size() == 0

    def test_size_after_overwrite(self):
        """测试覆盖键后大小不变"""
        c = Cache()
        c.set("key", "value1")
        c.set("key", "value2")
        assert c.size() == 1
