"""
图表生成 Agent 单元测试
测试图表生成的三种模式: LLM、规则、兜底
"""
import asyncio
import json
from app.agents.chart_generation_agent import ChartGenerationAgent


async def test_llm_generation():
    """测试 LLM 模式图表生成"""
    print("\n" + "=" * 80)
    print("测试 1: LLM 模式图表生成")
    print("=" * 80)
    
    agent = ChartGenerationAgent()
    
    # 准备测试数据
    template_id = "vegalite_1"  # Line Chart
    processed_data = [
        {"year": 2018, "count": 45},
        {"year": 2019, "count": 52},
        {"year": 2020, "count": 68},
        {"year": 2021, "count": 89},
        {"year": 2022, "count": 103}
    ]
    user_query = "展示过去几年的文献发表趋势"
    analysis_result = {
        "task_type": "trend",
        "key_fields": ["year", "count"]
    }
    
    print(f"📝 测试场景:")
    print(f"   - 模板ID: {template_id}")
    print(f"   - 用户查询: {user_query}")
    print(f"   - 数据行数: {len(processed_data)}")
    print(f"   - 数据字段: {list(processed_data[0].keys())}")
    
    # 执行生成
    result = await agent.run(
        template_id=template_id,
        processed_data=processed_data,
        user_query=user_query,
        analysis_result=analysis_result
    )
    
    print(f"\n✅ 生成完成:")
    print(f"   - 生成方法: {result.get('generation_method', 'N/A')}")
    print(f"   - 说明: {result.get('reasoning', 'N/A')}")
    
    # 验证结果
    if 'spec' in result:
        spec = result['spec']
        print(f"\n📊 Vega-Lite 规范:")
        print(f"   - Schema: {spec.get('$schema', 'N/A')}")
        print(f"   - Mark: {spec.get('mark', 'N/A')}")
        print(f"   - 数据行数: {len(spec.get('data', {}).get('values', []))}")
        print(f"   - 编码通道: {list(spec.get('encoding', {}).keys())}")
        
        # 详细验证
        has_schema = '$schema' in spec
        has_data = 'data' in spec and 'values' in spec['data']
        has_mark = 'mark' in spec
        has_encoding = 'encoding' in spec
        data_count_match = len(spec.get('data', {}).get('values', [])) == len(processed_data)
        
        all_valid = has_schema and has_data and has_mark and has_encoding and data_count_match
        
        print(f"\n🔍 规范验证:")
        print(f"   ✓ Schema: {'通过' if has_schema else '❌ 失败'}")
        print(f"   ✓ Data: {'通过' if has_data else '❌ 失败'}")
        print(f"   ✓ Mark: {'通过' if has_mark else '❌ 失败'}")
        print(f"   ✓ Encoding: {'通过' if has_encoding else '❌ 失败'}")
        print(f"   ✓ 数据完整性: {'通过' if data_count_match else '❌ 失败'}")
        print(f"\n   总体: {'✅ 全部通过' if all_valid else '❌ 部分失败'}")
        
        # 保存到文件
        output_file = "test_output_llm.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(spec, f, ensure_ascii=False, indent=2)
        print(f"\n💾 已保存到: {output_file}")
    else:
        print("\n❌ 未生成有效的图表规范")
    
    return result


async def test_rule_based_generation():
    """测试规则模式图表生成"""
    print("\n" + "=" * 80)
    print("测试 2: 规则模式图表生成")
    print("=" * 80)
    
    agent = ChartGenerationAgent()
    
    # 准备测试数据 - 使用不支持的模板库，强制降级到规则模式
    template_id = "echarts_1"  # 非 vega-lite，会降级
    processed_data = [
        {"category": "A", "value": 28},
        {"category": "B", "value": 55},
        {"category": "C", "value": 43},
        {"category": "D", "value": 91}
    ]
    user_query = "显示各类别的数值分布"
    
    print(f"📝 测试场景:")
    print(f"   - 模板ID: {template_id} (非 Vega-Lite，测试降级)")
    print(f"   - 用户查询: {user_query}")
    print(f"   - 数据行数: {len(processed_data)}")
    
    result = await agent.run(
        template_id=template_id,
        processed_data=processed_data,
        user_query=user_query
    )
    
    print(f"\n✅ 生成完成:")
    print(f"   - 生成方法: {result.get('generation_method', 'N/A')}")
    print(f"   - 说明: {result.get('reasoning', 'N/A')}")
    
    if 'spec' in result:
        spec = result['spec']
        print(f"\n📊 生成的图表:")
        print(f"   - Mark: {spec.get('mark', 'N/A')}")
        print(f"   - 数据行数: {len(spec.get('data', {}).get('values', []))}")
        
        output_file = "test_output_rule.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(spec, f, ensure_ascii=False, indent=2)
        print(f"\n💾 已保存到: {output_file}")
    
    return result


async def test_fallback_generation():
    """测试兜底模式图表生成"""
    print("\n" + "=" * 80)
    print("测试 3: 兜底模式图表生成")
    print("=" * 80)
    
    agent = ChartGenerationAgent()
    
    # 准备测试数据 - 使用无效的模板ID，强制兜底
    template_id = "invalid_template_id_12345"
    processed_data = [
        {"x": 1, "y": 10},
        {"x": 2, "y": 20},
        {"x": 3, "y": 15}
    ]
    user_query = "显示数据"
    
    print(f"📝 测试场景:")
    print(f"   - 模板ID: {template_id} (无效，测试兜底)")
    print(f"   - 数据行数: {len(processed_data)}")
    
    result = await agent.run(
        template_id=template_id,
        processed_data=processed_data,
        user_query=user_query
    )
    
    print(f"\n✅ 生成完成:")
    print(f"   - 生成方法: {result.get('generation_method', 'N/A')}")
    print(f"   - 说明: {result.get('reasoning', 'N/A')}")
    
    if 'spec' in result:
        spec = result['spec']
        print(f"\n📊 兜底图表:")
        print(f"   - Mark: {spec.get('mark', 'N/A')}")
        print(f"   - 数据行数: {len(spec.get('data', {}).get('values', []))}")
        
        output_file = "test_output_fallback.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(spec, f, ensure_ascii=False, indent=2)
        print(f"\n💾 已保存到: {output_file}")
    
    return result


async def test_complex_data():
    """测试复杂数据的图表生成"""
    print("\n" + "=" * 80)
    print("测试 4: 复杂数据图表生成")
    print("=" * 80)
    
    agent = ChartGenerationAgent()
    
    # 准备复杂数据
    template_id = "vegalite_3"  # Scatterplot
    processed_data = [
        {"horsepower": 130, "mpg": 18.0, "origin": "USA"},
        {"horsepower": 165, "mpg": 15.0, "origin": "USA"},
        {"horsepower": 150, "mpg": 16.0, "origin": "Europe"},
        {"horsepower": 140, "mpg": 17.0, "origin": "Japan"},
        {"horsepower": 198, "mpg": 14.0, "origin": "USA"},
        {"horsepower": 220, "mpg": 12.0, "origin": "USA"},
        {"horsepower": 110, "mpg": 22.0, "origin": "Japan"},
        {"horsepower": 105, "mpg": 24.0, "origin": "Japan"}
    ]
    user_query = "分析马力和油耗的关系"
    analysis_result = {
        "task_type": "correlation",
        "key_fields": ["horsepower", "mpg", "origin"]
    }
    
    print(f"📝 测试场景:")
    print(f"   - 模板ID: {template_id}")
    print(f"   - 用户查询: {user_query}")
    print(f"   - 数据行数: {len(processed_data)}")
    print(f"   - 数据字段: {list(processed_data[0].keys())}")
    
    result = await agent.run(
        template_id=template_id,
        processed_data=processed_data,
        user_query=user_query,
        analysis_result=analysis_result
    )
    
    print(f"\n✅ 生成完成:")
    print(f"   - 生成方法: {result.get('generation_method', 'N/A')}")
    print(f"   - 说明: {result.get('reasoning', 'N/A')[:150]}...")
    
    if 'spec' in result:
        spec = result['spec']
        print(f"\n📊 生成的图表:")
        print(f"   - Mark: {spec.get('mark', 'N/A')}")
        print(f"   - 数据行数: {len(spec.get('data', {}).get('values', []))}")
        print(f"   - 编码通道: {list(spec.get('encoding', {}).keys())}")
        
        # 检查是否包含颜色编码
        has_color = 'color' in spec.get('encoding', {})
        print(f"   - 多维度编码: {'✓ 包含颜色' if has_color else '单维度'}")
        
        output_file = "test_output_complex.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(spec, f, ensure_ascii=False, indent=2)
        print(f"\n💾 已保存到: {output_file}")
    
    return result


async def test_error_handling():
    """测试错误处理"""
    print("\n" + "=" * 80)
    print("测试 5: 错误处理")
    print("=" * 80)
    
    agent = ChartGenerationAgent()
    
    # 测试空数据
    print("\n5.1 测试空数据:")
    result1 = await agent.run(
        template_id="vegalite_1",
        processed_data=[],
        user_query="测试空数据"
    )
    print(f"   结果: {result1.get('generation_method', 'N/A')}")
    print(f"   说明: {result1.get('reasoning', 'N/A')[:80]}...")
    
    # 测试无效数据格式
    print("\n5.2 测试无效数据格式:")
    result2 = await agent.run(
        template_id="vegalite_1",
        processed_data="invalid_data",  # 不是列表
        user_query="测试无效数据"
    )
    print(f"   结果: {result2.get('generation_method', 'N/A')}")
    print(f"   说明: {result2.get('reasoning', 'N/A')[:80]}...")
    
    print("\n✅ 错误处理测试完成")


async def run_all_tests():
    """运行所有测试"""
    print("\n" + "🚀" * 40)
    print("图表生成 Agent 完整测试套件")
    print("🚀" * 40)
    
    results = {}
    
    # 测试 1: LLM 生成
    try:
        results['llm'] = await test_llm_generation()
    except Exception as e:
        print(f"\n❌ LLM 测试失败: {e}")
        results['llm'] = None
    
    # 测试 2: 规则生成
    try:
        results['rule'] = await test_rule_based_generation()
    except Exception as e:
        print(f"\n❌ 规则测试失败: {e}")
        results['rule'] = None
    
    # 测试 3: 兜底生成
    try:
        results['fallback'] = await test_fallback_generation()
    except Exception as e:
        print(f"\n❌ 兜底测试失败: {e}")
        results['fallback'] = None
    
    # 测试 4: 复杂数据
    try:
        results['complex'] = await test_complex_data()
    except Exception as e:
        print(f"\n❌ 复杂数据测试失败: {e}")
        results['complex'] = None
    
    # 测试 5: 错误处理
    try:
        await test_error_handling()
    except Exception as e:
        print(f"\n❌ 错误处理测试失败: {e}")
    
    # 总结
    print("\n" + "=" * 80)
    print("测试总结")
    print("=" * 80)
    
    success_count = sum(1 for v in results.values() if v is not None and 'spec' in v)
    total_count = len(results)
    
    print(f"\n✅ 成功: {success_count}/{total_count}")
    print(f"\n各测试状态:")
    print(f"   - LLM 生成: {'✅' if results.get('llm') and 'spec' in results['llm'] else '❌'}")
    print(f"   - 规则生成: {'✅' if results.get('rule') and 'spec' in results['rule'] else '❌'}")
    print(f"   - 兜底生成: {'✅' if results.get('fallback') and 'spec' in results['fallback'] else '❌'}")
    print(f"   - 复杂数据: {'✅' if results.get('complex') and 'spec' in results['complex'] else '❌'}")
    
    print(f"\n生成方法统计:")
    methods = {}
    for key, result in results.items():
        if result and 'generation_method' in result:
            method = result['generation_method']
            methods[method] = methods.get(method, 0) + 1
    
    for method, count in methods.items():
        print(f"   - {method}: {count} 次")
    
    print("\n" + "🎉" * 40)
    print("测试完成！所有生成的图表已保存为 JSON 文件")
    print("可以在 Vega Editor (https://vega.github.io/editor/) 中验证")
    print("🎉" * 40)


if __name__ == "__main__":
    asyncio.run(run_all_tests())
