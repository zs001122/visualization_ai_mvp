"""
性能监控工具
提供执行时间统计和性能指标收集
"""

import time
import asyncio
import functools
from typing import Callable, Any, Dict
from collections import defaultdict
from app.utils.logger import get_logger

logger = get_logger("performance")


class PerformanceMonitor:
    """性能监控器"""
    
    def __init__(self):
        self.metrics: Dict[str, list] = defaultdict(list)
    
    def record(self, name: str, duration: float):
        """记录执行时间"""
        self.metrics[name].append(duration)
    
    def get_stats(self, name: str) -> Dict[str, float]:
        """获取统计信息"""
        if name not in self.metrics or not self.metrics[name]:
            return {}
        
        durations = self.metrics[name]
        return {
            "count": len(durations),
            "total": sum(durations),
            "avg": sum(durations) / len(durations),
            "min": min(durations),
            "max": max(durations)
        }
    
    def get_all_stats(self) -> Dict[str, Dict[str, float]]:
        """获取所有统计信息"""
        return {name: self.get_stats(name) for name in self.metrics.keys()}
    
    def reset(self):
        """重置统计"""
        self.metrics.clear()


# 全局性能监控器
monitor = PerformanceMonitor()


def timing(name: str = None):
    """
    性能监控装饰器
    
    Args:
        name: 监控项名称，默认使用函数名
        
    Usage:
        @timing()
        async def my_function():
            pass
            
        @timing("custom_name")
        def another_function():
            pass
    """
    def decorator(func: Callable) -> Callable:
        metric_name = name or f"{func.__module__}.{func.__name__}"
        
        if asyncio.iscoroutinefunction(func):
            @functools.wraps(func)
            async def async_wrapper(*args, **kwargs) -> Any:
                start_time = time.time()
                try:
                    result = await func(*args, **kwargs)
                    return result
                finally:
                    duration = time.time() - start_time
                    monitor.record(metric_name, duration)
                    logger.debug(f"{metric_name} 执行时间: {duration:.3f}s")
            return async_wrapper
        else:
            @functools.wraps(func)
            def sync_wrapper(*args, **kwargs) -> Any:
                start_time = time.time()
                try:
                    result = func(*args, **kwargs)
                    return result
                finally:
                    duration = time.time() - start_time
                    monitor.record(metric_name, duration)
                    logger.debug(f"{metric_name} 执行时间: {duration:.3f}s")
            return sync_wrapper
    
    return decorator


class Timer:
    """上下文管理器形式的计时器"""
    
    def __init__(self, name: str, log: bool = True):
        self.name = name
        self.log = log
        self.start_time = None
        self.duration = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.duration = time.time() - self.start_time
        monitor.record(self.name, self.duration)
        if self.log:
            logger.debug(f"{self.name} 执行时间: {self.duration:.3f}s")
