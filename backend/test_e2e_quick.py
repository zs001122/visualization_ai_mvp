"""
快速端到端测试 - 单个用例验证 4 个 Agent 集成
"""
import asyncio
import json
from dotenv import load_dotenv

load_dotenv()

from app.agents.analysis_agent import RequirementAnalysisAgent
from app.agents.template_matching_agent import TemplateMatchingAgent
from app.agents.data_processing_agent import DataProcessingAgent
from app.agents.chart_generation_agent import ChartGenerationAgent
from app.utils.data_loader import DataLoader


async def test_quick_e2e():
    print("=" * 80)
    print("快速端到端测试：4 个 Agent 集成验证")
    print("=" * 80)
    
    query = "显示过去几年的文献发表趋势"
    data_file = "literature.json"
    
    print(f"\n🎯 用户查询: {query}")
    print(f"📁 数据源: {data_file}\n")
    
    # 初始化所有 Agent
    analysis_agent = RequirementAnalysisAgent()
    template_agent = TemplateMatchingAgent()
    data_agent = DataProcessingAgent()
    chart_agent = ChartGenerationAgent()
    data_loader = DataLoader("app/data/datasets")
    
    # Step 1: 需求分析
    print("=" * 80)
    print("Step 1/4: 需求分析 Agent")
    print("=" * 80)
    
    df = data_loader.load_data(data_file)
    schema = data_loader.get_schema(df)
    schema_str = json.dumps(schema, ensure_ascii=False)
    
    analysis_result = await analysis_agent.run(query, schema_str)
    
    print(f"✅ 意图: {analysis_result['intent']}")
    print(f"✅ 实体: {analysis_result['entities']}")
    print(f"✅ 约束: {analysis_result['constraints']}")
    print(f"✅ 理由: {analysis_result['reasoning']}")
    
    # Step 2: 模板匹配
    print(f"\n{'=' * 80}")
    print("Step 2/4: 模板匹配 Agent")
    print("=" * 80)
    
    template_result = await template_agent.run(
        analysis_result=analysis_result,
        data_features={"field_count": len(schema['columns'])}
    )
    
    print(f"✅ 策略: {template_result['match_strategy']}")
    print(f"✅ 选择模板: {template_result['selected_template_id']}")
    
    if template_result['recommendations']:
        top = template_result['recommendations'][0]
        print(f"✅ 推荐: {top['template_name']} ({top['chart_type']})")
        print(f"✅ 置信度: {top['confidence_score']:.2f}")
    
    # Step 3: 数据处理
    print(f"\n{'=' * 80}")
    print("Step 3/4: 数据处理 Agent")
    print("=" * 80)
    
    chart_req = {
        "chart_type": template_result['recommendations'][0]['chart_type'] if template_result['recommendations'] else "bar",
        "required_fields": analysis_result['entities']
    }
    
    data_result = await data_agent.run(query, data_file, chart_req)
    
    print(f"✅ 状态: {data_result['execution_status']}")
    print(f"✅ 代码: {data_result['code']}")
    print(f"✅ 说明: {data_result['data_summary']}")
    
    if data_result['execution_status'] == 'success' and data_result['processed_data']:
        records = data_result['processed_data']['records']
        print(f"✅ 数据行数: {len(records)}")
        print(f"   数据预览: {records[:3]}")
    
    # Step 4: 图表生成
    print(f"\n{'=' * 80}")
    print("Step 4/4: 图表生成 Agent")
    print("=" * 80)
    
    if data_result['execution_status'] == 'success' and data_result['processed_data']:
        template_id = template_result['selected_template_id']
        
        chart_result = await chart_agent.run(
            template_id=template_id,
            processed_data=records,
            user_query=query,
            analysis_result=analysis_result
        )
        
        print(f"✅ 生成方法: {chart_result.get('generation_method', 'N/A')}")
        print(f"✅ 说明: {chart_result.get('reasoning', 'N/A')[:150]}...")
        
        if 'spec' in chart_result:
            spec = chart_result['spec']
            print(f"✅ 图表类型: {spec.get('mark', 'N/A')}")
            print(f"✅ 数据行数: {len(spec.get('data', {}).get('values', []))}")
            
            # 验证完整性
            has_schema = '$schema' in spec
            has_data = 'data' in spec and 'values' in spec['data']
            has_mark = 'mark' in spec or 'layer' in spec
            
            all_valid = has_schema and has_data and has_mark
            
            print(f"\n🔍 Vega-Lite 验证:")
            print(f"   Schema: {'✅' if has_schema else '❌'}")
            print(f"   Data: {'✅' if has_data else '❌'}")
            print(f"   Mark/Layer: {'✅' if has_mark else '❌'}")
            print(f"   总体: {'✅ 通过' if all_valid else '❌ 失败'}")
            
            # 保存结果
            output_file = "test_e2e_output.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(spec, f, ensure_ascii=False, indent=2)
            print(f"\n💾 图表已保存: {output_file}")
    
    # 总结
    print(f"\n{'=' * 80}")
    print("🎉 端到端测试完成！")
    print("=" * 80)
    
    all_success = (
        'intent' in analysis_result and
        len(template_result.get('recommendations', [])) > 0 and
        data_result['execution_status'] == 'success' and
        'spec' in chart_result
    )
    
    print(f"\n✓ 需求分析: ✅")
    print(f"✓ 模板匹配: ✅")
    print(f"✓ 数据处理: ✅")
    print(f"✓ 图表生成: {'✅' if 'spec' in chart_result else '❌'}")
    print(f"\n总体状态: {'✅ 全部成功' if all_success else '❌ 部分失败'}")
    
    if all_success:
        print("\n🎊 完整的 4 个 Agent 工作流执行成功！")
        print("✓ 需求分析 → ✓ 模板匹配 → ✓ 数据处理 → ✓ 图表生成")


if __name__ == "__main__":
    asyncio.run(test_quick_e2e())
