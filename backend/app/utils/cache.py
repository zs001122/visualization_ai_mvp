"""
缓存工具
提供 LLM 响应缓存和通用缓存功能
"""

import hashlib
import json
from typing import Any, Optional, Callable
from functools import wraps
from datetime import datetime, timedelta
from app.utils.logger import get_logger

logger = get_logger("cache")


class SimpleCache:
    """简单的内存缓存"""
    
    def __init__(self, ttl_seconds: int = 3600):
        """
        Args:
            ttl_seconds: 缓存过期时间（秒），默认 1 小时
        """
        self.cache = {}
        self.ttl = ttl_seconds
    
    def _is_expired(self, timestamp: datetime) -> bool:
        """检查是否过期"""
        return datetime.now() - timestamp > timedelta(seconds=self.ttl)
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存"""
        if key in self.cache:
            value, timestamp = self.cache[key]
            if not self._is_expired(timestamp):
                logger.debug(f"缓存命中: {key}")
                return value
            else:
                # 过期则删除
                del self.cache[key]
                logger.debug(f"缓存过期: {key}")
        return None
    
    def set(self, key: str, value: Any):
        """设置缓存"""
        self.cache[key] = (value, datetime.now())
        logger.debug(f"缓存设置: {key}")
    
    def delete(self, key: str):
        """删除缓存"""
        if key in self.cache:
            del self.cache[key]
            logger.debug(f"缓存删除: {key}")
    
    def clear(self):
        """清空缓存"""
        count = len(self.cache)
        self.cache.clear()
        logger.info(f"缓存清空: {count} 项")
    
    def get_stats(self) -> dict:
        """获取缓存统计"""
        total = len(self.cache)
        expired = sum(1 for _, (_, ts) in self.cache.items() if self._is_expired(ts))
        return {
            "total": total,
            "valid": total - expired,
            "expired": expired
        }


def cache_key(*args, **kwargs) -> str:
    """
    生成缓存键
    基于参数生成 MD5 哈希
    """
    # 将参数转换为可序列化的字符串
    key_data = {
        "args": str(args),
        "kwargs": sorted(kwargs.items())
    }
    key_str = json.dumps(key_data, sort_keys=True)
    return hashlib.md5(key_str.encode()).hexdigest()


def cached(cache_instance: SimpleCache, key_prefix: str = ""):
    """
    缓存装饰器
    
    Args:
        cache_instance: 缓存实例
        key_prefix: 缓存键前缀
        
    Usage:
        cache = SimpleCache(ttl_seconds=3600)
        
        @cached(cache, key_prefix="my_func")
        async def my_function(arg1, arg2):
            return expensive_operation(arg1, arg2)
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            # 生成缓存键
            key = f"{key_prefix}:{cache_key(*args, **kwargs)}"
            
            # 尝试从缓存获取
            cached_value = cache_instance.get(key)
            if cached_value is not None:
                return cached_value
            
            # 调用原函数
            result = await func(*args, **kwargs)
            
            # 缓存结果
            cache_instance.set(key, result)
            
            return result
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            # 生成缓存键
            key = f"{key_prefix}:{cache_key(*args, **kwargs)}"
            
            # 尝试从缓存获取
            cached_value = cache_instance.get(key)
            if cached_value is not None:
                return cached_value
            
            # 调用原函数
            result = func(*args, **kwargs)
            
            # 缓存结果
            cache_instance.set(key, result)
            
            return result
        
        # 根据函数类型返回对应的包装器
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


# 全局缓存实例
llm_cache = SimpleCache(ttl_seconds=3600)  # LLM 响应缓存 1 小时
template_cache = SimpleCache(ttl_seconds=86400)  # 模板缓存 24 小时
data_cache = SimpleCache(ttl_seconds=1800)  # 数据缓存 30 分钟

