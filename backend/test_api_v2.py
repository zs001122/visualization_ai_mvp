"""
测试 LangGraph 工作流集成的 API
"""
import asyncio
import httpx
import json


async def test_v2_api():
    """测试 V2 API 端点"""
    base_url = "http://localhost:8000/api/chart"
    
    print("=" * 80)
    print("测试 LangGraph 工作流 API (V2)")
    print("=" * 80)
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        # 测试用例
        test_cases = [
            {
                "query": "展示过去几年的文献发表趋势",
                "data_source": "literature.json"
            },
            {
                "query": "比较不同年份的文献数量",
                "data_source": "literature.json"
            }
        ]
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n{'#' * 80}")
            print(f"测试用例 {i}: {test_case['query']}")
            print(f"{'#' * 80}")
            
            try:
                # 调用 V2 API
                response = await client.post(
                    f"{base_url}/v2/generate_chart",
                    json=test_case,
                    timeout=120.0
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    print(f"\n✅ API 调用成功")
                    print(f"   状态: {'成功' if result['success'] else '失败'}")
                    print(f"   消息: {result['message']}")
                    
                    # 打印处理步骤
                    print(f"\n📋 处理步骤:")
                    for step in result.get('process_steps', []):
                        status_icon = "✅" if step['status'] == 'success' else "❌"
                        print(f"   {status_icon} {step['step_name']}: {step['description']}")
                    
                    # 保存图表规范
                    if result['success'] and result.get('chart_spec'):
                        output_file = f"api_v2_output_{i}.json"
                        with open(output_file, 'w', encoding='utf-8') as f:
                            json.dump(result['chart_spec'], f, ensure_ascii=False, indent=2)
                        print(f"\n💾 图表已保存: {output_file}")
                    
                    if not result['success']:
                        print(f"\n❌ 错误: {result.get('error', 'Unknown')}")
                    
                else:
                    print(f"\n❌ HTTP 错误: {response.status_code}")
                    print(f"   响应: {response.text}")
                    
            except Exception as e:
                print(f"\n❌ 测试失败: {str(e)}")
        
        # 测试获取模板列表
        print(f"\n{'=' * 80}")
        print("测试获取模板列表 API")
        print(f"{'=' * 80}")
        
        try:
            response = await client.get(f"{base_url}/v2/templates")
            if response.status_code == 200:
                templates = response.json()
                print(f"✅ 成功获取模板信息")
                print(f"   {templates}")
            else:
                print(f"❌ HTTP 错误: {response.status_code}")
        except Exception as e:
            print(f"❌ 请求失败: {str(e)}")
        
        # 测试获取数据源列表
        print(f"\n{'=' * 80}")
        print("测试获取数据源列表 API")
        print(f"{'=' * 80}")
        
        try:
            response = await client.get(f"{base_url}/v2/data_sources")
            if response.status_code == 200:
                data_sources = response.json()
                print(f"✅ 成功获取数据源列表")
                for ds in data_sources.get('data_sources', []):
                    print(f"   - {ds['name']}: {ds['description']}")
            else:
                print(f"❌ HTTP 错误: {response.status_code}")
        except Exception as e:
            print(f"❌ 请求失败: {str(e)}")
    
    print(f"\n{'=' * 80}")
    print("测试完成")
    print(f"{'=' * 80}")


if __name__ == "__main__":
    print("\n⚠️  请确保后端服务正在运行: uvicorn app.main:app --reload")
    print("   启动命令: cd backend && source venv/bin/activate && uvicorn app.main:app --reload\n")
    
    asyncio.run(test_v2_api())
"""
测试 LangGraph 工作流集成的 API
"""
import asyncio
import httpx
import json


async def test_v2_api():
    """测试 V2 API 端点"""
    base_url = "http://localhost:8000/api/chart"
    
    print("=" * 80)
    print("测试 LangGraph 工作流 API (V2)")
    print("=" * 80)
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        # 测试用例
        test_cases = [
            {
                "query": "展示过去几年的文献发表趋势",
                "data_source": "literature.json"
            },
            {
                "query": "比较不同年份的文献数量",
                "data_source": "literature.json"
            }
        ]
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n{'#' * 80}")
            print(f"测试用例 {i}: {test_case['query']}")
            print(f"{'#' * 80}")
            
            try:
                # 调用 V2 API
                response = await client.post(
                    f"{base_url}/v2/generate_chart",
                    json=test_case,
                    timeout=120.0
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    print(f"\n✅ API 调用成功")
                    print(f"   状态: {'成功' if result['success'] else '失败'}")
                    print(f"   消息: {result['message']}")
                    
                    # 打印处理步骤
                    print(f"\n📋 处理步骤:")
                    for step in result.get('process_steps', []):
                        status_icon = "✅" if step['status'] == 'success' else "❌"
                        print(f"   {status_icon} {step['step_name']}: {step['description']}")
                    
                    # 保存图表规范
                    if result['success'] and result.get('chart_spec'):
                        output_file = f"api_v2_output_{i}.json"
                        with open(output_file, 'w', encoding='utf-8') as f:
                            json.dump(result['chart_spec'], f, ensure_ascii=False, indent=2)
                        print(f"\n💾 图表已保存: {output_file}")
                    
                    if not result['success']:
                        print(f"\n❌ 错误: {result.get('error', 'Unknown')}")
                    
                else:
                    print(f"\n❌ HTTP 错误: {response.status_code}")
                    print(f"   响应: {response.text}")
                    
            except Exception as e:
                print(f"\n❌ 测试失败: {str(e)}")
        
        # 测试获取模板列表
        print(f"\n{'=' * 80}")
        print("测试获取模板列表 API")
        print(f"{'=' * 80}")
        
        try:
            response = await client.get(f"{base_url}/v2/templates")
            if response.status_code == 200:
                templates = response.json()
                print(f"✅ 成功获取模板信息")
                print(f"   {templates}")
            else:
                print(f"❌ HTTP 错误: {response.status_code}")
        except Exception as e:
            print(f"❌ 请求失败: {str(e)}")
        
        # 测试获取数据源列表
        print(f"\n{'=' * 80}")
        print("测试获取数据源列表 API")
        print(f"{'=' * 80}")
        
        try:
            response = await client.get(f"{base_url}/v2/data_sources")
            if response.status_code == 200:
                data_sources = response.json()
                print(f"✅ 成功获取数据源列表")
                for ds in data_sources.get('data_sources', []):
                    print(f"   - {ds['name']}: {ds['description']}")
            else:
                print(f"❌ HTTP 错误: {response.status_code}")
        except Exception as e:
            print(f"❌ 请求失败: {str(e)}")
    
    print(f"\n{'=' * 80}")
    print("测试完成")
    print(f"{'=' * 80}")


if __name__ == "__main__":
    print("\n⚠️  请确保后端服务正在运行: uvicorn app.main:app --reload")
    print("   启动命令: cd backend && source venv/bin/activate && uvicorn app.main:app --reload\n")
    
    asyncio.run(test_v2_api())
