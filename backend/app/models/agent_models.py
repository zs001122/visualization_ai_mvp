from pydantic import BaseModel, Field
from typing import List, Optional, Literal, Dict, Any

class AnalysisOutput(BaseModel):
    """需求分析Agent的输出模型"""
    intent: Literal["comparison", "trend", "distribution", "composition", "relationship", "spatial", "general"] = Field(
        ..., 
        description="The primary visualization intent of the user query."
    )
    entities: List[str] = Field(
        default=[], 
        description="Key entities or data fields mentioned in the query (e.g., 'sales', 'year', 'category')."
    )
    constraints: List[str] = Field(
        default=[], 
        description="Specific constraints or filters mentioned (e.g., 'top 10', 'in 2023', 'red color')."
    )
    reasoning: str = Field(
        ..., 
        description="Brief explanation of why this intent was chosen."
    )

class DataProcessOutput(BaseModel):
    """数据处理Agent的输出模型"""
    code: str = Field(..., description="生成的 Pandas 代码")
    processed_data: Optional[Dict[str, Any]] = Field(
        default=None, 
        description="处理后的数据（JSON 格式）"
    )
    data_summary: str = Field(..., description="数据处理的简要说明")
    execution_status: Literal["success", "failed"] = Field(
        ..., 
        description="代码执行状态"
    )
    error_message: Optional[str] = Field(
        default=None, 
        description="错误信息（如果有）"
    )
