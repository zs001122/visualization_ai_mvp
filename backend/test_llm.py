"""
快速测试 LLM 代码生成功能
"""
import asyncio
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

from app.agents.data_processing_agent import DataProcessingAgent

async def test_llm_code_generation():
    print("=" * 60)
    print("测试 LLM 代码生成 (DeepSeek-V3)")
    print("=" * 60)
    
    agent = DataProcessingAgent()
    
    # 测试：统计每年文献数
    print("\n📋 查询: 显示每年的文献数量趋势")
    
    result = await agent.run(
        user_query="显示每年的文献数量趋势",
        data_filename="literature.json",
        chart_requirements={"chart_type": "line", "required_fields": ["year", "count"]}
    )
    
    print(f"\n🎯 执行状态: {result['execution_status']}")
    
    if result['execution_status'] == 'success':
        print(f"✅ 成功生成并执行代码")
        print(f"\n生成的代码:")
        print(f">>> {result['code']}")
        print(f"\n说明: {result['data_summary']}")
        
        if result['processed_data']:
            data = result['processed_data']['records']
            print(f"\n数据量: {len(data)} 行")
            print(f"前 5 行:")
            for i, record in enumerate(data[:5], 1):
                print(f"  {i}. {record}")
    else:
        print(f"❌ 执行失败")
        print(f"错误: {result['error_message']}")

if __name__ == "__main__":
    asyncio.run(test_llm_code_generation())
