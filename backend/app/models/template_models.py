from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class TemplateRecommendation(BaseModel):
    """模板推荐输出模型"""
    template_id: str = Field(..., description="推荐的模板ID")
    template_name: str = Field(..., description="模板名称")
    chart_type: str = Field(..., description="图表类型")
    library: str = Field(..., description="图表库 (d3/vega-lite)")
    confidence_score: float = Field(..., description="推荐置信度 (0-1)")
    reasoning: str = Field(..., description="推荐理由")
    
class TemplateMatchOutput(BaseModel):
    """模板匹配Agent的输出模型"""
    recommendations: List[TemplateRecommendation] = Field(
        ..., 
        description="推荐的模板列表（按置信度降序）"
    )
    selected_template_id: str = Field(..., description="最终选择的模板ID")
    match_strategy: str = Field(
        ..., 
        description="匹配策略 (vector_search, rule_based, llm_rerank)"
    )
