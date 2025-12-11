"""
图表生成 Agent 测试
"""
import asyncio
import json
from app.agents.chart_generation_agent import ChartGenerationAgent


async def test_chart_generation():
    print("=" * 70)
    print("测试图表生成 Agent")
    print("=" * 70)
    
    agent = ChartGenerationAgent()
    
    # 测试用例 1: 折线图 - 年份趋势
    print("\n测试用例 1: 折线图 - 年份趋势")
    print("-" * 70)
    
    data = [
        {"year": 2000, "count": 31},
        {"year": 2001, "count": 33},
        {"year": 2002, "count": 31},
        {"year": 2003, "count": 48},
        {"year": 2004, "count": 87}
    ]
    
    # 使用一个折线图模板（从实际测试中获取的 ID）
    template_id = "8387402c-54f6-458f-a279-5ad8a001711b"  # Line Chart with Highlighted Rectangles
    
    result = await agent.run(
        template_id=template_id,
        processed_data=data,
        user_query="显示过去几年的文献发表趋势"
    )
    
    print(f"生成方法: {result['generation_method']}")
    print(f"说明: {result['reasoning']}")
    print(f"\nVega-Lite 规范:")
    print(json.dumps(result['vega_lite_spec'], indent=2, ensure_ascii=False)[:500])
    print("...")
    
    # 验证
    spec = result['vega_lite_spec']
    assert '$schema' in spec, "缺少 $schema 字段"
    assert 'data' in spec, "缺少 data 字段"
    
    # Vega-Lite 可能使用 mark 或 layer 结构
    has_mark = 'mark' in spec or 'layer' in spec
    assert has_mark, "缺少 mark 或 layer 字段"
    
    assert len(spec['data']['values']) == 5, "数据行数不匹配"
    
    # 显示图表结构
    if 'mark' in spec:
        print(f"\n图表类型: 单层 - mark: {spec['mark']}")
    elif 'layer' in spec:
        print(f"\n图表类型: 多层 - {len(spec['layer'])} 层")
        for i, layer in enumerate(spec['layer']):
            print(f"  层 {i+1}: {layer.get('mark', 'N/A')}")
    
    print("\n✅ 测试用例 1 通过")
    
    # 测试用例 2: 使用规则模式
    print("\n\n测试用例 2: 规则模式生成")
    print("-" * 70)
    
    # 创建一个没有 LLM 的 agent 实例来测试规则模式
    agent_no_llm = ChartGenerationAgent()
    agent_no_llm.client = None  # 强制使用规则模式
    
    result = await agent_no_llm.run(
        template_id=template_id,
        processed_data=data,
        user_query="年份文献统计"
    )
    
    print(f"生成方法: {result['generation_method']}")
    print(f"说明: {result['reasoning']}")
    print(f"\nVega-Lite 规范 (部分):")
    spec = result['vega_lite_spec']
    print(f"  - title: {spec.get('title')}")
    print(f"  - mark: {spec.get('mark')}")
    print(f"  - x field: {spec.get('encoding', {}).get('x', {}).get('field')}")
    print(f"  - y field: {spec.get('encoding', {}).get('y', {}).get('field')}")
    print(f"  - 数据行数: {len(spec['data']['values'])}")
    
    assert spec['data']['values'] == data, "数据未正确注入"
    print("\n✅ 测试用例 2 通过")
    
    # 测试用例 3: 兜底模式
    print("\n\n测试用例 3: 兜底模式（无效模板ID）")
    print("-" * 70)
    
    result = await agent.run(
        template_id="invalid-id",
        processed_data=data,
        user_query="测试查询"
    )
    
    print(f"生成方法: {result['generation_method']}")
    print(f"说明: {result['reasoning']}")
    assert result['generation_method'] == 'fallback', "应该使用兜底模式"
    print("\n✅ 测试用例 3 通过")
    
    print("\n" + "=" * 70)
    print("🎉 所有测试通过！")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(test_chart_generation())
