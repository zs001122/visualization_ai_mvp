"""
图表生成服务 - LangGraph 工作流版本
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional
from app.workflows.chart_workflow import ChartWorkflow
from app.models.response import ChartGenerationResponse, ProcessStep


class ChartGenerationServiceV2:
    """图表生成服务类 - 使用 LangGraph 工作流"""
    
    def __init__(self):
        """初始化服务"""
        self.workflow = ChartWorkflow()
        self.data_dir = Path(__file__).parent.parent / "data"
        self.datasets_dir = self.data_dir / "datasets"
        
    async def generate_chart(self, query: str, data_source: Optional[str] = None) -> ChartGenerationResponse:
        """
        使用 LangGraph 工作流生成图表
        
        Args:
            query: 用户查询
            data_source: 数据源文件名（如 "literature.json"）
            
        Returns:
            ChartGenerationResponse
        """
        try:
            # 如果没有指定数据源，使用默认的 literature.json
            if not data_source:
                data_source = "literature.json"
            
            # 运行 LangGraph 工作流
            result = await self.workflow.run(
                user_query=query,
                data_filename=data_source
            )
            
            # 构建处理步骤
            process_steps = []
            
            # Step 1: 需求分析
            if result.get("analysis"):
                process_steps.append(ProcessStep(
                    step_name="需求分析",
                    status="success" if not result.get("error") else "failed",
                    description=f"识别到意图: {result['analysis'].get('intent', 'N/A')}",
                    result={
                        "intent": result['analysis'].get('intent', ''),
                        "entities": result['analysis'].get('entities', []),
                        "constraints": result['analysis'].get('constraints', [])
                    }
                ))
            
            # Step 2: 模板匹配
            if result.get("template"):
                template_info = result["template"].get("recommendations", [{}])[0]
                process_steps.append(ProcessStep(
                    step_name="模板匹配",
                    status="success",
                    description=f"匹配到图表类型: {template_info.get('chart_type', 'N/A')}",
                    result={
                        "template_name": template_info.get('template_name', ''),
                        "chart_type": template_info.get('chart_type', ''),
                        "confidence": template_info.get('confidence_score', 0)
                    }
                ))
            
            # Step 3: 数据处理
            if result.get("data"):
                process_steps.append(ProcessStep(
                    step_name="数据处理",
                    status="success" if result["data"].get("status") == "success" else "failed",
                    description=f"成功处理 {result['data'].get('row_count', 0)} 条数据",
                    result={
                        "row_count": result['data'].get('row_count', 0),
                        "code": result['data'].get('code', '')
                    }
                ))
            
            # Step 4: 图表生成
            if result.get("chart"):
                process_steps.append(ProcessStep(
                    step_name="图表生成",
                    status="success" if result["chart"].get("spec") else "failed",
                    description=f"使用 {result['chart'].get('method', 'N/A')} 方法生成图表",
                    result={
                        "method": result['chart'].get('method', ''),
                        "reasoning": result['chart'].get('reasoning', '')[:200]  # 截断过长的说明
                    }
                ))
            
            # 返回响应
            if result.get("success"):
                return ChartGenerationResponse(
                    success=True,
                    message="图表生成成功",
                    chart_spec=result["chart"]["spec"],
                    process_steps=process_steps
                )
            else:
                return ChartGenerationResponse(
                    success=False,
                    message="图表生成失败",
                    error=result.get("error", "未知错误"),
                    process_steps=process_steps
                )
                
        except Exception as e:
            # 错误处理
            return ChartGenerationResponse(
                success=False,
                message="图表生成失败",
                error=str(e),
                process_steps=[
                    ProcessStep(
                        step_name="错误处理",
                        status="failed",
                        description=f"系统错误: {str(e)}"
                    )
                ]
            )
    
    def get_available_templates(self):
        """获取可用模板列表"""
        # 从工作流获取模板数量
        template_count = len(self.workflow.chart_agent.templates)
        return {
            "total": template_count,
            "libraries": ["vega-lite", "d3"],
            "description": f"共 {template_count} 个图表模板，支持 Vega-Lite 和 D3"
        }
    
    def get_available_data_sources(self):
        """获取可用数据源列表"""
        data_sources = []
        
        # 扫描数据集目录
        if self.datasets_dir.exists():
            for file_path in self.datasets_dir.glob("*.json"):
                data_sources.append({
                    "name": file_path.stem,
                    "filename": file_path.name,
                    "description": f"{file_path.stem} 数据集"
                })
        
        return data_sources
