"""
监控 API 端点
提供性能统计和缓存状态查询
"""

from fastapi import APIRouter
from app.utils.performance import monitor
from app.utils.cache import llm_cache, template_cache, data_cache

router = APIRouter()


@router.get("/performance")
async def get_performance_stats():
    """
    获取性能统计信息
    
    Returns:
        所有监控项的性能统计
    """
    stats = monitor.get_all_stats()
    
    # 格式化输出
    formatted_stats = {}
    for name, metrics in stats.items():
        formatted_stats[name] = {
            "调用次数": metrics.get("count", 0),
            "总耗时(秒)": round(metrics.get("total", 0), 3),
            "平均耗时(秒)": round(metrics.get("avg", 0), 3),
            "最小耗时(秒)": round(metrics.get("min", 0), 3),
            "最大耗时(秒)": round(metrics.get("max", 0), 3)
        }
    
    return {
        "success": True,
        "data": formatted_stats,
        "total_metrics": len(formatted_stats)
    }


@router.post("/performance/reset")
async def reset_performance_stats():
    """重置性能统计"""
    monitor.reset()
    return {
        "success": True,
        "message": "性能统计已重置"
    }


@router.get("/cache")
async def get_cache_stats():
    """
    获取缓存统计信息
    
    Returns:
        各个缓存的统计信息
    """
    return {
        "success": True,
        "data": {
            "llm_cache": {
                "ttl": "1小时",
                **llm_cache.get_stats()
            },
            "template_cache": {
                "ttl": "24小时",
                **template_cache.get_stats()
            },
            "data_cache": {
                "ttl": "30分钟",
                **data_cache.get_stats()
            }
        }
    }


@router.post("/cache/clear")
async def clear_all_caches():
    """清空所有缓存"""
    llm_cache.clear()
    template_cache.clear()
    data_cache.clear()
    
    return {
        "success": True,
        "message": "所有缓存已清空"
    }


@router.post("/cache/clear/{cache_type}")
async def clear_specific_cache(cache_type: str):
    """
    清空指定缓存
    
    Args:
        cache_type: 缓存类型 (llm/template/data)
    """
    cache_map = {
        "llm": llm_cache,
        "template": template_cache,
        "data": data_cache
    }
    
    if cache_type not in cache_map:
        return {
            "success": False,
            "error": f"无效的缓存类型: {cache_type}，支持的类型: llm, template, data"
        }
    
    cache_map[cache_type].clear()
    
    return {
        "success": True,
        "message": f"{cache_type} 缓存已清空"
    }


@router.get("/health")
async def health_check():
    """
    健康检查
    
    Returns:
        系统健康状态
    """
    return {
        "success": True,
        "status": "healthy",
        "service": "Visualization AI MVP",
        "version": "1.0.0"
    }
