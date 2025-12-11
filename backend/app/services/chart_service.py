"""
图表生成服务 - MVP版本(硬编码逻辑)
"""

import json
import pandas as pd
from pathlib import Path
from typing import Dict, Any, Optional
from app.models.response import ChartGenerationResponse, ProcessStep

class ChartGenerationService:
    """图表生成服务类"""
    
    def __init__(self):
        self.data_dir = Path(__file__).parent.parent / "data"
        self.templates_dir = self.data_dir / "templates"
        self.datasets_dir = self.data_dir / "datasets"
        
    async def generate_chart(self, query: str, data_source: Optional[str] = None) -> ChartGenerationResponse:
        """
        生成图表的主流程 - MVP版本使用硬编码逻辑
        
        Args:
            query: 用户查询
            data_source: 数据源
            
        Returns:
            ChartGenerationResponse
        """
        process_steps = []
        
        # 步骤1: 需求分析 (MVP: 简单关键词匹配)
        analysis_result = self._analyze_requirement(query)
        process_steps.append(ProcessStep(
            step_name="需求分析",
            status="success",
            description=f"识别到意图: {analysis_result['intent']}",
            result=analysis_result
        ))
        
        # 步骤2: 模板匹配 (MVP: 直接返回预设模板)
        template = self._match_template(analysis_result)
        process_steps.append(ProcessStep(
            step_name="模板匹配",
            status="success",
            description=f"匹配到图表类型: {template['chart_type']}",
            result={"template_name": template['name']}
        ))
        
        # 步骤3: 数据处理 (MVP: 加载预处理好的数据)
        data = self._process_data(analysis_result, data_source)
        process_steps.append(ProcessStep(
            step_name="数据处理",
            status="success",
            description=f"成功加载 {len(data['values'])} 条数据",
            result={"data_count": len(data['values'])}
        ))
        
        # 步骤4: 生成图表 (MVP: 简单填充模板)
        chart_spec = self._generate_chart_spec(template, data, analysis_result)
        process_steps.append(ProcessStep(
            step_name="图表生成",
            status="success",
            description="成功生成Vega-Lite规约"
        ))
        
        return ChartGenerationResponse(
            success=True,
            message="图表生成成功",
            chart_spec=chart_spec,
            process_steps=process_steps
        )
    
    def _analyze_requirement(self, query: str) -> Dict[str, Any]:
        """
        需求分析 - MVP版本使用简单关键词匹配
        """
        query_lower = query.lower()
        
        # 简单的关键词匹配
        if "年份" in query or "时间" in query or "趋势" in query:
            return {
                "intent": "时间趋势分析",
                "chart_type": "bar",
                "x_field": "year",
                "y_field": "count",
                "aggregation": "count_by_year"
            }
        elif "分布" in query or "统计" in query:
            return {
                "intent": "分布统计",
                "chart_type": "bar",
                "x_field": "category",
                "y_field": "count",
                "aggregation": "count_by_category"
            }
        else:
            # 默认返回年份统计
            return {
                "intent": "默认统计",
                "chart_type": "bar",
                "x_field": "year",
                "y_field": "count",
                "aggregation": "count_by_year"
            }
    
    def _match_template(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        模板匹配 - MVP版本返回预设模板
        """
        chart_type = analysis_result.get("chart_type", "bar")
        
        if chart_type == "bar":
            return {
                "name": "Simple Bar Chart",
                "chart_type": "bar",
                "description": "简单柱状图"
            }
        else:
            return {
                "name": "Default Chart",
                "chart_type": "bar",
                "description": "默认图表"
            }
    
    def _process_data(self, analysis_result: Dict[str, Any], data_source: Optional[str]) -> Dict[str, Any]:
        """
        数据处理 - MVP版本加载预处理好的数据
        """
        # MVP: 使用硬编码的示例数据
        # 实际项目中这里会加载真实数据并进行处理
        
        aggregation = analysis_result.get("aggregation", "count_by_year")
        
        if aggregation == "count_by_year":
            # 模拟文献年份统计数据
            data = {
                "values": [
                    {"year": 2018, "count": 450},
                    {"year": 2019, "count": 520},
                    {"year": 2020, "count": 680},
                    {"year": 2021, "count": 750},
                    {"year": 2022, "count": 820},
                    {"year": 2023, "count": 890},
                    {"year": 2024, "count": 950}
                ]
            }
        else:
            # 默认数据
            data = {
                "values": [
                    {"category": "A", "count": 100},
                    {"category": "B", "count": 150},
                    {"category": "C", "count": 200}
                ]
            }
        
        return data
    
    def _generate_chart_spec(self, template: Dict[str, Any], data: Dict[str, Any], 
                            analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        生成Vega-Lite图表规约
        """
        x_field = analysis_result.get("x_field", "year")
        y_field = analysis_result.get("y_field", "count")
        
        chart_spec = {
            "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
            "description": f"{analysis_result['intent']}可视化",
            "width": 600,
            "height": 400,
            "data": data,
            "mark": {
                "type": "bar",
                "color": "#4C78A8",
                "tooltip": True
            },
            "encoding": {
                "x": {
                    "field": x_field,
                    "type": "ordinal" if x_field == "year" else "nominal",
                    "axis": {
                        "labelAngle": 0,
                        "title": "年份" if x_field == "year" else "类别"
                    }
                },
                "y": {
                    "field": y_field,
                    "type": "quantitative",
                    "axis": {
                        "title": "数量"
                    }
                }
            },
            "config": {
                "axis": {
                    "labelFontSize": 12,
                    "titleFontSize": 14
                }
            }
        }
        
        return chart_spec
    
    def get_available_templates(self):
        """获取可用模板列表"""
        return [
            {"name": "Simple Bar Chart", "type": "bar", "description": "简单柱状图"},
            {"name": "Line Chart", "type": "line", "description": "折线图"},
            {"name": "Scatter Plot", "type": "scatter", "description": "散点图"}
        ]
    
    def get_available_data_sources(self):
        """获取可用数据源列表"""
        return [
            {"name": "literature", "description": "文献数据", "count": 6109},
            {"name": "sentiment", "description": "舆情数据", "count": 20000}
        ]
