import asyncio
import os
from app.agents.analysis_agent import RequirementAnalysisAgent

# 模拟Schema
MOCK_SCHEMA = """
{
  "columns": [
    {"name": "year", "type": "int64"},
    {"name": "sales", "type": "float64"},
    {"name": "category", "type": "object"},
    {"name": "profit", "type": "float64"}
  ],
  "row_count": 1000
}
"""

async def test_agent():
    print("Testing Requirement Analysis Agent...")
    
    # 检查是否有API Key，如果没有，提示将运行在Mock模式
    if not os.getenv("OPENAI_API_KEY"):
        print("Note: No OPENAI_API_KEY set. Expecting Mock results.")
    
    agent = RequirementAnalysisAgent()
    
    queries = [
        "Show me the sales trend over the years",
        "Compare profit across different categories",
        "What is the distribution of sales?",
        "Show me the relationship between sales and profit"
    ]
    
    for q in queries:
        print(f"\nQuery: {q}")
        result = await agent.run(q, MOCK_SCHEMA)
        print(f"Result: {result}")
        
        # 简单的断言验证
        if "trend" in q.lower():
            assert result['intent'] == 'trend'
        elif "compare" in q.lower():
            assert result['intent'] == 'comparison'
        elif "distribution" in q.lower():
            assert result['intent'] == 'distribution'

if __name__ == "__main__":
    asyncio.run(test_agent())
