"""
请求数据模型
"""

from pydantic import BaseModel, Field
from typing import Optional

class ChartGenerationRequest(BaseModel):
    """图表生成请求"""
    query: str = Field(..., description="用户输入的自然语言问题")
    data_source: Optional[str] = Field(None, description="数据源名称,如 'literature' 或 'sentiment'")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "展示近几年文献的年份分布",
                "data_source": "literature"
            }
        }
