"""
Day 6 优化测试脚本
测试日志、性能监控、缓存等功能
"""

import asyncio
import httpx
import json
import time


async def test_monitoring_apis():
    """测试监控 API"""
    base_url = "http://localhost:8888"
    
    print("=" * 80)
    print("Day 6 优化功能测试")
    print("=" * 80)
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        
        # 1. 健康检查
        print("\n1️⃣  测试健康检查 API")
        print("-" * 80)
        try:
            response = await client.get(f"{base_url}/api/monitoring/health")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 健康检查成功")
                print(f"   服务: {data.get('service')}")
                print(f"   版本: {data.get('version')}")
                print(f"   状态: {data.get('status')}")
            else:
                print(f"❌ HTTP 错误: {response.status_code}")
        except Exception as e:
            print(f"❌ 请求失败: {str(e)}")
        
        # 2. 运行一些工作流生成性能数据
        print("\n2️⃣  运行工作流生成性能数据")
        print("-" * 80)
        
        test_queries = [
            "展示过去几年的文献发表趋势",
            "比较不同年份的文献数量"
        ]
        
        for i, query in enumerate(test_queries, 1):
            try:
                print(f"\n   测试 {i}: {query}")
                start_time = time.time()
                
                response = await client.post(
                    f"{base_url}/api/chart/v2/generate_chart",
                    json={
                        "query": query,
                        "data_source": "literature.json"
                    }
                )
                
                duration = time.time() - start_time
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"   ✅ 成功 - 耗时: {duration:.2f}s")
                    print(f"   状态: {result.get('success')}")
                else:
                    print(f"   ❌ HTTP 错误: {response.status_code}")
                    
            except Exception as e:
                print(f"   ❌ 请求失败: {str(e)}")
        
        # 3. 查看性能统计
        print("\n3️⃣  查看性能统计")
        print("-" * 80)
        try:
            response = await client.get(f"{base_url}/api/monitoring/performance")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 性能统计获取成功")
                print(f"   监控项数量: {data.get('total_metrics')}")
                
                # 显示关键指标
                stats = data.get('data', {})
                for name, metrics in list(stats.items())[:5]:  # 显示前5个
                    print(f"\n   📊 {name}:")
                    print(f"      调用次数: {metrics.get('调用次数')}")
                    print(f"      平均耗时: {metrics.get('平均耗时(秒)')}s")
                    print(f"      最大耗时: {metrics.get('最大耗时(秒)')}s")
            else:
                print(f"❌ HTTP 错误: {response.status_code}")
        except Exception as e:
            print(f"❌ 请求失败: {str(e)}")
        
        # 4. 查看缓存统计
        print("\n4️⃣  查看缓存统计")
        print("-" * 80)
        try:
            response = await client.get(f"{base_url}/api/monitoring/cache")
            if response.status_code == 200:
                data = response.json()
                print(f"✅ 缓存统计获取成功")
                
                caches = data.get('data', {})
                for cache_name, stats in caches.items():
                    print(f"\n   💾 {cache_name}:")
                    print(f"      TTL: {stats.get('ttl')}")
                    print(f"      总数: {stats.get('total')}")
                    print(f"      有效: {stats.get('valid')}")
                    print(f"      过期: {stats.get('expired')}")
            else:
                print(f"❌ HTTP 错误: {response.status_code}")
        except Exception as e:
            print(f"❌ 请求失败: {str(e)}")
        
        # 5. 测试缓存清理（可选）
        print("\n5️⃣  测试缓存清理（跳过，避免影响）")
        print("-" * 80)
        print("   ⏭️  跳过缓存清理测试")
        
        # 如果要测试，取消注释：
        # try:
        #     response = await client.post(f"{base_url}/api/monitoring/cache/clear/llm")
        #     if response.status_code == 200:
        #         print(f"✅ LLM 缓存清理成功")
        #     else:
        #         print(f"❌ HTTP 错误: {response.status_code}")
        # except Exception as e:
        #     print(f"❌ 请求失败: {str(e)}")
    
    print("\n" + "=" * 80)
    print("✅ Day 6 优化功能测试完成")
    print("=" * 80)


async def test_logger():
    """测试日志功能"""
    print("\n" + "=" * 80)
    print("测试日志系统")
    print("=" * 80)
    
    from app.utils.logger import get_logger
    
    logger = get_logger("test")
    
    logger.debug("这是一条调试信息")
    logger.info("这是一条普通信息")
    logger.warning("这是一条警告信息")
    logger.error("这是一条错误信息")
    
    print("✅ 日志系统测试完成（请检查控制台输出和日志文件）")


async def test_performance_decorator():
    """测试性能监控装饰器"""
    print("\n" + "=" * 80)
    print("测试性能监控装饰器")
    print("=" * 80)
    
    from app.utils.performance import timing, monitor
    
    @timing("test_function")
    async def slow_function():
        await asyncio.sleep(0.1)
        return "完成"
    
    # 调用几次
    for i in range(3):
        result = await slow_function()
        print(f"   调用 {i+1}: {result}")
    
    # 查看统计
    stats = monitor.get_stats("test_function")
    print(f"\n📊 性能统计:")
    print(f"   调用次数: {stats.get('count')}")
    print(f"   平均耗时: {stats.get('avg'):.3f}s")
    print(f"   最小耗时: {stats.get('min'):.3f}s")
    print(f"   最大耗时: {stats.get('max'):.3f}s")
    
    print("✅ 性能监控装饰器测试完成")


async def main():
    """主测试函数"""
    # 测试日志
    await test_logger()
    
    # 测试性能装饰器
    await test_performance_decorator()
    
    # 测试监控 API（需要后端服务运行）
    print("\n⚠️  监控 API 测试需要后端服务运行")
    print("   启动命令: cd backend && source venv/bin/activate && uvicorn app.main:app --reload")
    
    try:
        await test_monitoring_apis()
    except Exception as e:
        print(f"\n❌ 监控 API 测试失败: {str(e)}")
        print("   请确保后端服务正在运行")


if __name__ == "__main__":
    asyncio.run(main())
