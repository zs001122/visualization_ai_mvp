"""
LangGraph 工作流测试
验证 4 个 Agent 的串联编排
"""
import asyncio
import json
from dotenv import load_dotenv

load_dotenv()

from app.workflows.chart_workflow import ChartWorkflow


async def test_workflow():
    """测试完整的 LangGraph 工作流"""
    print("=" * 80)
    print("LangGraph 工作流测试")
    print("=" * 80)
    
    # 初始化工作流
    workflow = ChartWorkflow()
    
    # 测试用例
    test_cases = [
        {
            "query": "展示过去几年的文献发表趋势",
            "data_file": "literature.json"
        },
        {
            "query": "比较不同年份的文献数量",
            "data_file": "literature.json"
        }
    ]
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'#'*80}")
        print(f"测试用例 {i}/{len(test_cases)}")
        print(f"{'#'*80}")
        
        result = await workflow.run(
            user_query=test_case["query"],
            data_filename=test_case["data_file"]
        )
        
        results.append(result)
        
        # 保存结果
        if result["success"]:
            output_file = f"langgraph_output_{i}.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(result["chart"]["spec"], f, ensure_ascii=False, indent=2)
            print(f"\n💾 图表已保存: {output_file}")
    
    # 总结
    print(f"\n{'='*80}")
    print("测试总结")
    print(f"{'='*80}")
    
    success_count = sum(1 for r in results if r["success"])
    print(f"✅ 成功: {success_count}/{len(results)}")
    
    for i, result in enumerate(results, 1):
        status = "✅" if result["success"] else "❌"
        print(f"{status} 测试用例 {i}: {test_cases[i-1]['query']}")
        if result["success"]:
            print(f"   - 意图: {result['analysis'].get('intent', 'N/A')}")
            print(f"   - 图表: {result['template'].get('recommendations', [{}])[0].get('chart_type', 'N/A')}")
            print(f"   - 数据: {result['data']['row_count']} 行")
            print(f"   - 方法: {result['chart']['method']}")
        else:
            print(f"   - 错误: {result['error']}")
    
    print(f"\n{'='*80}")
    if success_count == len(results):
        print("🎉 所有测试通过！LangGraph 工作流运行正常！")
    else:
        print(f"⚠️  {len(results) - success_count} 个测试失败")
    print(f"{'='*80}")


async def test_single_workflow():
    """测试单个工作流（用于快速验证）"""
    print("\n" + "=" * 80)
    print("快速验证测试")
    print("=" * 80)
    
    workflow = ChartWorkflow()
    
    result = await workflow.run(
        user_query="我想看看这些年文献发表的趋势",
        data_filename="literature.json"
    )
    
    if result["success"]:
        print("\n✅ 工作流执行成功!")
        print(f"   图表类型: {result['template'].get('recommendations', [{}])[0].get('chart_type', 'N/A')}")
        print(f"   数据行数: {result['data']['row_count']}")
        print(f"   生成方法: {result['chart']['method']}")
        
        # 保存结果
        with open("langgraph_quick_test.json", 'w', encoding='utf-8') as f:
            json.dump(result["chart"]["spec"], f, ensure_ascii=False, indent=2)
        print(f"\n💾 图表已保存: langgraph_quick_test.json")
    else:
        print(f"\n❌ 工作流执行失败: {result['error']}")


if __name__ == "__main__":
    # 运行完整测试
    asyncio.run(test_workflow())
    
    # 或者运行快速测试
    # asyncio.run(test_single_workflow())
