import asyncio
import os
import json
from app.agents.template_matching_agent import TemplateMatchingAgent

# 模拟需求分析的结果
MOCK_ANALYSIS_RESULTS = [
    {
        "intent": "comparison",
        "entities": ["category", "sales"],
        "constraints": [],
        "reasoning": "用户想比较不同类别的销售数据"
    },
    {
        "intent": "trend",
        "entities": ["year", "profit"],
        "constraints": ["last 5 years"],
        "reasoning": "用户想查看近5年的利润趋势"
    },
    {
        "intent": "distribution",
        "entities": ["age"],
        "constraints": [],
        "reasoning": "用户想了解年龄分布"
    },
    {
        "intent": "relationship",
        "entities": ["sales", "profit"],
        "constraints": [],
        "reasoning": "用户想探索销售和利润的关系"
    }
]

async def test_template_matching():
    print("=" * 60)
    print("测试模板匹配 Agent")
    print("=" * 60)
    
    # 检查 API Key
    if not os.getenv("SILICONFLOW_API_KEY"):
        print("\n⚠️  注意: SILICONFLOW_API_KEY 未设置")
        print("   - 向量检索将使用 Mock 模式（关键词匹配）")
        print("   - LLM 重排序将不可用\n")
    
    # 初始化 Agent
    agent = TemplateMatchingAgent()
    
    # 测试用例
    for i, analysis in enumerate(MOCK_ANALYSIS_RESULTS, 1):
        print(f"\n{'─' * 60}")
        print(f"测试用例 {i}: {analysis['intent'].upper()}")
        print(f"{'─' * 60}")
        print(f"📋 需求分析结果:")
        print(json.dumps(analysis, ensure_ascii=False, indent=2))
        
        # 执行模板匹配
        result = await agent.run(
            analysis_result=analysis,
            data_features={"field_count": len(analysis['entities'])}
        )
        
        print(f"\n🎯 模板匹配结果:")
        print(f"   匹配策略: {result['match_strategy']}")
        print(f"   选择模板: {result['selected_template_id']}")
        print(f"\n📊 推荐列表:")
        
        for j, rec in enumerate(result['recommendations'][:3], 1):
            print(f"   {j}. {rec['template_name']} ({rec['chart_type']})")
            print(f"      置信度: {rec['confidence_score']:.2f}")
            print(f"      图表库: {rec['library']}")
            print(f"      理由: {rec['reasoning']}")
            print()
        
        # 简单断言
        if analysis['intent'] == 'comparison':
            # 对比类应该推荐 bar 或类似图表
            assert any('bar' in rec['chart_type'].lower() or 'column' in rec['chart_type'].lower() 
                      for rec in result['recommendations'][:3]), \
                "对比意图应该推荐柱状图类型"
        
        elif analysis['intent'] == 'trend':
            # 趋势类应该推荐 line 图表
            assert any('line' in rec['chart_type'].lower() 
                      for rec in result['recommendations'][:3]), \
                "趋势意图应该推荐折线图类型"
        
        print("✅ 测试通过\n")
    
    print("=" * 60)
    print("🎉 所有测试用例通过！")
    print("=" * 60)

async def test_specific_query():
    """测试特定查询：Comparison of categories"""
    print("\n" + "=" * 60)
    print("特定测试: 'Comparison of categories'")
    print("=" * 60)
    
    agent = TemplateMatchingAgent()
    
    analysis_result = {
        "intent": "comparison",
        "entities": ["categories"],
        "constraints": [],
        "reasoning": "用户想比较不同分类"
    }
    
    result = await agent.run(analysis_result)
    
    print(f"\n推荐图表: {result['recommendations'][0]['template_name']}")
    print(f"图表类型: {result['recommendations'][0]['chart_type']}")
    print(f"推荐理由: {result['recommendations'][0]['reasoning']}")
    
    assert 'bar' in result['recommendations'][0]['chart_type'].lower(), \
        "Comparison 应该推荐柱状图"
    
    print("\n✅ 验证通过：成功推荐柱状图进行分类对比")

if __name__ == "__main__":
    # 运行主测试
    asyncio.run(test_template_matching())
    
    # 运行特定查询测试
    asyncio.run(test_specific_query())
