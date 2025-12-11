"""
响应数据模型
"""

from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional

class ProcessStep(BaseModel):
    """处理步骤信息"""
    step_name: str = Field(..., description="步骤名称")
    status: str = Field(..., description="状态: success, failed, skipped")
    description: str = Field(..., description="步骤描述")
    result: Optional[Dict[str, Any]] = Field(None, description="步骤结果")

class ChartGenerationResponse(BaseModel):
    """图表生成响应"""
    success: bool = Field(..., description="是否成功生成图表")
    message: str = Field(..., description="响应消息")
    chart_spec: Optional[Dict[str, Any]] = Field(None, description="Vega-Lite图表规约")
    process_steps: List[ProcessStep] = Field(default_factory=list, description="处理步骤详情")
    error: Optional[str] = Field(None, description="错误信息")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "图表生成成功",
                "chart_spec": {
                    "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
                    "description": "文献年份分布",
                    "data": {"values": []},
                    "mark": "bar",
                    "encoding": {}
                },
                "process_steps": [
                    {
                        "step_name": "需求分析",
                        "status": "success",
                        "description": "成功解析用户意图"
                    }
                ]
            }
        }
