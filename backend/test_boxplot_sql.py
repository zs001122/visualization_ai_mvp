"""
测试箱线图场景的 Text2SQL 实现
"""
import asyncio
from app.agents.data_processing_agent import DataProcessingAgent
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

async def test_boxplot_query():
    """测试箱线图数据查询"""
    print("=" * 80)
    print("测试箱线图场景的 SQL 查询")
    print("=" * 80)
    
    agent = DataProcessingAgent()
    
    # 测试用例：按年份区间统计引用数分布
    test_cases = [
        {
            "name": "箱线图 - 年份和引用数",
            "query": "展示不同年份区间的引用数分布",
            "chart_req": {
                "chart_type": "boxplot",
                "required_fields": ["year", "cited"]
            }
        },
        {
            "name": "箱线图 - 2000年后数据",
            "query": "展示2000年后每年的引用数分布",
            "chart_req": {
                "chart_type": "boxplot",
                "required_fields": ["year", "cited"]
            }
        }
    ]
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n{'─' * 80}")
        print(f"测试 {i}: {case['name']}")
        print(f"{'─' * 80}")
        print(f"查询: {case['query']}")
        
        result = await agent.run(
            user_query=case['query'],
            data_filename="literature.json",
            chart_requirements=case['chart_req']
        )
        
        print(f"\n执行状态: {result['execution_status']}")
        print(f"生成 SQL: {result['code']}")
        print(f"说明: {result['data_summary']}")
        
        if result['execution_status'] == 'success' and result['processed_data']:
            records = result['processed_data']['records']
            print(f"\n✅ 成功处理 {len(records)} 行数据")
            print(f"数据预览（前 5 行）:")
            for j, record in enumerate(records[:5], 1):
                print(f"   {j}. {record}")
            
            # 验证字段
            if len(records) > 0:
                has_year = 'year' in records[0]
                has_cited = 'cited' in records[0]
                print(f"\n字段验证:")
                print(f"   ✓ year 字段: {'存在' if has_year else '缺失'}")
                print(f"   ✓ cited 字段: {'存在' if has_cited else '缺失'}")
        else:
            print(f"\n❌ 执行失败: {result.get('error_message', 'Unknown')}")
    
    print("\n" + "=" * 80)
    print("测试完成！")
    print("=" * 80)

if __name__ == "__main__":
    asyncio.run(test_boxplot_query())
