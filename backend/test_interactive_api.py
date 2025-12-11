"""
测试交互式API
"""

import requests
import json

API_BASE_URL = "http://localhost:8888/api/interactive"

def test_step_analysis():
    """测试需求分析步骤"""
    print("\n=== 测试需求分析步骤 ===")
    
    response = requests.post(
        f"{API_BASE_URL}/step/analysis",
        json={
            "query": "展示近几年文献的年份分布趋势",
            "data_source": "literature.json"
        }
    )
    
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    return result


def test_step_template_matching(analysis_output):
    """测试模板匹配步骤"""
    print("\n=== 测试模板匹配步骤 ===")
    
    response = requests.post(
        f"{API_BASE_URL}/step/template_matching",
        json={
            "query": "展示近几年文献的年份分布趋势",
            "data_source": "literature.json",
            "previous_output": analysis_output
        }
    )
    
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    return result


def test_step_data_processing(template_output):
    """测试数据处理步骤"""
    print("\n=== 测试数据处理步骤 ===")
    
    response = requests.post(
        f"{API_BASE_URL}/step/data_processing",
        json={
            "query": "展示近几年文献的年份分布趋势",
            "data_source": "literature.json",
            "previous_output": template_output
        }
    )
    
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    return result


def test_step_chart_generation(data_output):
    """测试图表生成步骤"""
    print("\n=== 测试图表生成步骤 ===")
    
    response = requests.post(
        f"{API_BASE_URL}/step/chart_generation",
        json={
            "query": "展示近几年文献的年份分布趋势",
            "data_source": "literature.json",
            "previous_output": data_output
        }
    )
    
    print(f"状态码: {response.status_code}")
    result = response.json()
    print(f"结果: {json.dumps(result, indent=2, ensure_ascii=False)}")
    return result


def test_full_workflow():
    """测试完整工作流"""
    print("\n" + "="*60)
    print("开始测试完整交互式工作流")
    print("="*60)
    
    try:
        # 步骤1: 需求分析
        analysis_result = test_step_analysis()
        if not analysis_result.get('success'):
            print("需求分析失败!")
            return
        
        # 步骤2: 模板匹配
        template_result = test_step_template_matching(analysis_result.get('output'))
        if not template_result.get('success'):
            print("模板匹配失败!")
            return
        
        # 步骤3: 数据处理
        data_result = test_step_data_processing(template_result.get('output'))
        if not data_result.get('success'):
            print("数据处理失败!")
            return
        
        # 步骤4: 图表生成
        chart_result = test_step_chart_generation(data_result.get('output'))
        if not chart_result.get('success'):
            print("图表生成失败!")
            return
        
        print("\n" + "="*60)
        print("✓ 完整工作流测试成功!")
        print("="*60)
        
        # 保存最终结果
        with open('test_interactive_output.json', 'w', encoding='utf-8') as f:
            json.dump({
                'analysis': analysis_result,
                'template': template_result,
                'data': data_result,
                'chart': chart_result
            }, f, indent=2, ensure_ascii=False)
        
        print("结果已保存到 test_interactive_output.json")
        
    except Exception as e:
        print(f"\n测试失败: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_full_workflow()
