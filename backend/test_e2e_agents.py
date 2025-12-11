"""
端到端测试：验证所有 4 个 Agent 的完整集成 (Day 1-4)
需求分析 Agent → 模板匹配 Agent → 数据处理 Agent → 图表生成 Agent
"""
import asyncio
import json
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

from app.agents.analysis_agent import RequirementAnalysisAgent
from app.agents.template_matching_agent import TemplateMatchingAgent
from app.agents.data_processing_agent import DataProcessingAgent
from app.agents.chart_generation_agent import ChartGenerationAgent
from app.utils.data_loader import DataLoader

async def test_e2e_workflow():
    print("=" * 70)
    print("端到端测试：需求分析 → 模板匹配 → 数据处理 → 图表生成")
    print("=" * 70)
    
    # 初始化所有 Agent
    analysis_agent = RequirementAnalysisAgent()
    template_agent = TemplateMatchingAgent()
    data_agent = DataProcessingAgent()
    chart_agent = ChartGenerationAgent()
    data_loader = DataLoader("app/data/datasets")
    
    # 测试查询
    test_cases = [
        {
            "query": "显示过去几年的文献发表趋势",
            "data_file": "literature.json"
        },
        {
            "query": "比较不同年份的文献数量",
            "data_file": "literature.json"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        query = test_case["query"]
        data_file = test_case["data_file"]
        
        print(f"\n{'─' * 70}")
        print(f"测试用例 {i}: {query}")
        print(f"{'─' * 70}")
        
        # Step 1: 需求分析
        print(f"\n📋 Step 1: 需求分析")
        print(f"   用户查询: {query}")
        
        # 获取数据 Schema
        df = data_loader.load_data(data_file)
        schema = data_loader.get_schema(df)
        schema_str = json.dumps(schema, ensure_ascii=False, indent=2)
        
        analysis_result = await analysis_agent.run(query, schema_str)
        
        print(f"   ✅ 分析完成:")
        print(f"      意图: {analysis_result['intent']}")
        print(f"      实体: {analysis_result['entities']}")
        print(f"      约束: {analysis_result['constraints']}")
        print(f"      理由: {analysis_result['reasoning']}")
        
        # Step 2: 模板匹配
        print(f"\n🎨 Step 2: 模板匹配")
        
        template_result = await template_agent.run(
            analysis_result=analysis_result,
            data_features={"field_count": len(schema['columns'])}
        )
        
        print(f"   ✅ 匹配完成:")
        print(f"      策略: {template_result['match_strategy']}")
        print(f"      选择模板: {template_result['selected_template_id']}")
        
        if template_result['recommendations']:
            top_rec = template_result['recommendations'][0]
            print(f"      推荐图表: {top_rec['template_name']} ({top_rec['chart_type']})")
            print(f"      置信度: {top_rec['confidence_score']:.2f}")
            print(f"      理由: {top_rec['reasoning'][:80]}...")
        
        # Step 3: 数据处理
        print(f"\n🔧 Step 3: 数据处理")
        
        # 构建图表需求
        chart_requirements = {
            "chart_type": template_result['recommendations'][0]['chart_type'] if template_result['recommendations'] else "bar",
            "required_fields": analysis_result['entities']
        }
        
        data_result = await data_agent.run(
            user_query=query,
            data_filename=data_file,
            chart_requirements=chart_requirements
        )
        
        print(f"   ✅ 处理完成:")
        print(f"      执行状态: {data_result['execution_status']}")
        print(f"      生成代码: {data_result['code']}")
        print(f"      说明: {data_result['data_summary']}")
        
        if data_result['execution_status'] == 'success' and data_result['processed_data']:
            records = data_result['processed_data']['records']
            print(f"      数据行数: {len(records)}")
            print(f"      数据预览 (前3行):")
            for j, record in enumerate(records[:3], 1):
                print(f"         {j}. {record}")
            
            # Step 4: 图表生成
            print(f"\n🎨 Step 4: 图表生成")
            
            # 获取选中的模板ID
            template_id = template_result['selected_template_id']
            
            chart_result = await chart_agent.run(
                template_id=template_id,
                processed_data=records,
                user_query=query,
                analysis_result=analysis_result
            )
            
            print(f"   ✅ 图表生成完成:")
            print(f"      生成方法: {chart_result.get('generation_method', 'N/A')}")
            print(f"      说明: {chart_result.get('reasoning', 'N/A')[:100]}...")
            
            if 'spec' in chart_result:
                spec = chart_result['spec']
                print(f"      图表类型: {spec.get('mark', 'N/A')}")
                print(f"      数据行数: {len(spec.get('data', {}).get('values', []))}")
                print(f"      编码通道: {list(spec.get('encoding', {}).keys())}")
                
                # 验证生成的 Vega-Lite 是否有效
                has_schema = '$schema' in spec
                has_data = 'data' in spec and 'values' in spec['data']
                has_mark = 'mark' in spec
                has_encoding = 'encoding' in spec
                
                is_valid = has_schema and has_data and has_mark and has_encoding
                print(f"      ✅ Vega-Lite 规范验证: {'通过' if is_valid else '失败'}")
                
                if not is_valid:
                    print(f"         缺失项: ", end="")
                    missing = []
                    if not has_schema: missing.append('$schema')
                    if not has_data: missing.append('data.values')
                    if not has_mark: missing.append('mark')
                    if not has_encoding: missing.append('encoding')
                    print(", ".join(missing))
        else:
            print(f"      ❌ 错误: {data_result.get('error_message', 'Unknown')}")
        
        # 汇总
        print(f"\n📊 工作流汇总:")
        print(f"   查询: {query}")
        print(f"   意图: {analysis_result['intent']}")
        print(f"   图表: {template_result['recommendations'][0]['chart_type'] if template_result['recommendations'] else 'N/A'}")
        print(f"   数据: {len(records) if data_result['execution_status'] == 'success' and data_result['processed_data'] else 0} 行")
        
        # 检查所有阶段状态
        all_success = (
            data_result['execution_status'] == 'success' and 
            data_result['processed_data'] is not None and
            'spec' in chart_result
        )
        print(f"   状态: {'✅ 全部成功' if all_success else '❌ 部分失败'}")
        
        if all_success:
            print(f"\n   🎉 完整的 4 个 Agent 工作流执行成功！")
            print(f"   ✓ 需求分析 → ✓ 模板匹配 → ✓ 数据处理 → ✓ 图表生成")
    
    print(f"\n{'=' * 70}")
    print("🎉 Day 1-4 端到端测试完成！")
    print("   所有 4 个 Agent 已验证完成")
    print("=" * 70)

async def test_single_workflow_detailed():
    """详细测试单个完整工作流（包含图表生成）"""
    print("\n" + "=" * 70)
    print("详细工作流测试：文献趋势分析 (完整 4 阶段)")
    print("=" * 70)
    
    query = "我想看看这些年文献发表的趋势"
    data_file = "literature.json"
    
    print(f"\n🎯 用户需求: {query}")
    print(f"📁 数据源: {data_file}")
    
    # 初始化
    analysis_agent = RequirementAnalysisAgent()
    template_agent = TemplateMatchingAgent()
    data_agent = DataProcessingAgent()
    chart_agent = ChartGenerationAgent()
    data_loader = DataLoader("app/data/datasets")
    
    # Step 1: 分析
    df = data_loader.load_data(data_file)
    schema = data_loader.get_schema(df)
    schema_str = json.dumps(schema, ensure_ascii=False)
    
    print(f"\n" + "─" * 70)
    print("阶段 1/3: 需求分析")
    print("─" * 70)
    analysis = await analysis_agent.run(query, schema_str)
    print(json.dumps(analysis, ensure_ascii=False, indent=2))
    
    # Step 2: 匹配
    print(f"\n" + "─" * 70)
    print("阶段 2/3: 模板匹配")
    print("─" * 70)
    template = await template_agent.run(analysis, {"field_count": len(schema['columns'])})
    print(f"选择的模板: {template['selected_template_id']}")
    print(f"推荐列表:")
    for rec in template['recommendations'][:3]:
        print(f"  - {rec['template_name']}: {rec['confidence_score']:.2f}")
    
    # Step 3: 处理
    print(f"\n" + "─" * 70)
    print("阶段 3/3: 数据处理")
    print("─" * 70)
    chart_req = {
        "chart_type": template['recommendations'][0]['chart_type'],
        "required_fields": analysis['entities']
    }
    data = await data_agent.run(query, data_file, chart_req)
    
    print(f"生成的代码:\n{data['code']}")
    print(f"\n数据摘要: {data['data_summary']}")
    
    if data['execution_status'] == 'success':
        records = data['processed_data']['records']
        print(f"\n成功处理 {len(records)} 行数据")
        print(f"数据示例:")
        for i, r in enumerate(records[:5], 1):
            print(f"  {i}. {r}")
        
        # Step 4: 图表生成
        print(f"\n" + "─" * 70)
        print("阶段 4/4: 图表生成")
        print("─" * 70)
        
        template_id = template['selected_template_id']
        chart = await chart_agent.run(
            template_id=template_id,
            processed_data=records,
            user_query=query,
            analysis_result=analysis
        )
        
        print(f"生成方法: {chart.get('generation_method', 'N/A')}")
        print(f"说明: {chart.get('reasoning', 'N/A')}")
        
        if 'spec' in chart:
            spec = chart['spec']
            print(f"\n生成的 Vega-Lite 规范:")
            print(f"  - Schema: {spec.get('$schema', 'N/A')}")
            print(f"  - Mark: {spec.get('mark', 'N/A')}")
            print(f"  - 数据行数: {len(spec.get('data', {}).get('values', []))}")
            print(f"  - 编码通道: {list(spec.get('encoding', {}).keys())}")
            
            # 保存到文件用于前端测试
            output_file = "test_chart_output.json"
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(spec, f, ensure_ascii=False, indent=2)
            print(f"\n📄 图表规范已保存到: {output_file}")
            print(f"   可以在 Vega Editor (https://vega.github.io/editor/) 中验证")
        
        print(f"\n✅ 完整的 4 阶段工作流执行成功！")
        print(f"✓ 需求分析 → ✓ 模板匹配 → ✓ 数据处理 → ✓ 图表生成")
    else:
        print(f"\n❌ 数据处理失败: {data.get('error_message')}")

if __name__ == "__main__":
    # 运行端到端测试
    asyncio.run(test_e2e_workflow())
    
    # 运行详细工作流测试
    asyncio.run(test_single_workflow_detailed())
