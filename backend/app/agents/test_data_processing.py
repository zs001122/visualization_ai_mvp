import asyncio
import os
import json
from app.agents.data_processing_agent import DataProcessingAgent
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 测试用例
TEST_CASES = [
    {
        "name": "统计每年的文献数量",
        "user_query": "显示每年的文献数量趋势",
        "data_filename": "literature.json",
        "chart_requirements": {
            "chart_type": "line",
            "required_fields": ["year", "count"]
        },
        "expected_columns": ["year", "count"]
    },
    {
        "name": "统计前 10 年的文献数量",
        "user_query": "显示文献数量最多的前 10 年",
        "data_filename": "literature.json",
        "chart_requirements": {
            "chart_type": "bar",
            "required_fields": ["year", "count"]
        },
        "expected_columns": ["year", "count"]
    },
    {
        "name": "简单查询（无特定需求）",
        "user_query": "显示文献数据",
        "data_filename": "literature.json",
        "chart_requirements": None,
        "expected_columns": None  # 任意列都可以
    }
]

async def test_data_processing():
    print("=" * 60)
    print("测试数据处理 Agent")
    print("=" * 60)
    
    # 检查 API Key
    if not os.getenv("SILICONFLOW_API_KEY"):
        print("\n⚠️  注意: SILICONFLOW_API_KEY 未设置")
        print("   将使用基础规则生成代码\n")
    
    # 初始化 Agent
    agent = DataProcessingAgent()
    
    # 测试用例
    for i, test_case in enumerate(TEST_CASES, 1):
        print(f"\n{'─' * 60}")
        print(f"测试用例 {i}: {test_case['name']}")
        print(f"{'─' * 60}")
        print(f"📋 用户查询: {test_case['user_query']}")
        print(f"📁 数据文件: {test_case['data_filename']}")
        
        if test_case['chart_requirements']:
            print(f"📊 图表需求: {test_case['chart_requirements']}")
        
        # 执行数据处理
        result = await agent.run(
            user_query=test_case['user_query'],
            data_filename=test_case['data_filename'],
            chart_requirements=test_case['chart_requirements']
        )
        
        print(f"\n🎯 处理结果:")
        print(f"   执行状态: {result['execution_status']}")
        
        if result['execution_status'] == 'success':
            print(f"   数据摘要: {result['data_summary']}")
            print(f"   生成代码:")
            print(f"   >>> {result['code']}")
            
            if result['processed_data']:
                records = result['processed_data']['records']
                print(f"\n   ✅ 成功处理 {len(records)} 行数据")
                print(f"   数据预览（前 3 行）:")
                for j, record in enumerate(records[:3], 1):
                    print(f"      {j}. {record}")
                
                # 验证列名（如果有期望列）
                if test_case['expected_columns'] and len(records) > 0:
                    actual_columns = set(records[0].keys())
                    expected_columns = set(test_case['expected_columns'])
                    assert expected_columns.issubset(actual_columns), \
                        f"期望列 {expected_columns} 不在结果中 {actual_columns}"
                    print(f"   ✅ 列名验证通过")
        else:
            print(f"   ❌ 执行失败: {result['error_message']}")
        
        print()
    
    print("=" * 60)
    print("🎉 所有测试用例执行完成！")
    print("=" * 60)

async def test_specific_query():
    """特定测试：从 literature.json 统计每年的文献数量"""
    print("\n" + "=" * 60)
    print("特定验证: 统计每年的文献数量")
    print("=" * 60)
    
    agent = DataProcessingAgent()
    
    result = await agent.run(
        user_query="统计每年的文献数量",
        data_filename="literature.json",
        chart_requirements={"chart_type": "line", "required_fields": ["year", "count"]}
    )
    
    assert result['execution_status'] == 'success', "执行失败"
    assert result['processed_data'] is not None, "未返回数据"
    
    records = result['processed_data']['records']
    print(f"\n✅ 成功统计：共 {len(records)} 年的数据")
    print(f"数据示例:")
    for record in records[:5]:
        print(f"   年份 {record['year']}: {record['count']} 篇文献")
    
    # 验证数据合理性
    assert len(records) > 0, "未返回任何数据"
    assert 'year' in records[0], "缺少 year 字段"
    assert 'count' in records[0], "缺少 count 字段"
    
    print("\n✅ 验证通过：成功从 literature.json 统计每年的文献数量")

if __name__ == "__main__":
    # 运行主测试
    asyncio.run(test_data_processing())
    
    # 运行特定查询测试
    asyncio.run(test_specific_query())
