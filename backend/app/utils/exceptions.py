"""
自定义异常类和异常处理
"""

from typing import Any, Dict, Optional


class VisualizationAIException(Exception):
    """基础异常类"""
    
    def __init__(
        self,
        message: str,
        error_code: str = "UNKNOWN_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "error_code": self.error_code,
            "message": self.message,
            "details": self.details
        }


class AgentException(VisualizationAIException):
    """Agent 执行异常"""
    
    def __init__(self, agent_name: str, message: str, details: Optional[Dict] = None):
        super().__init__(
            message=f"{agent_name} 执行失败: {message}",
            error_code="AGENT_ERROR",
            details={**(details or {}), "agent": agent_name}
        )


class DataLoadException(VisualizationAIException):
    """数据加载异常"""
    
    def __init__(self, message: str, filename: Optional[str] = None):
        super().__init__(
            message=f"数据加载失败: {message}",
            error_code="DATA_LOAD_ERROR",
            details={"filename": filename} if filename else {}
        )


class TemplateNotFoundException(VisualizationAIException):
    """模板未找到异常"""
    
    def __init__(self, template_id: str):
        super().__init__(
            message=f"未找到模板: {template_id}",
            error_code="TEMPLATE_NOT_FOUND",
            details={"template_id": template_id}
        )


class LLMException(VisualizationAIException):
    """LLM 调用异常"""
    
    def __init__(self, message: str, model: Optional[str] = None):
        super().__init__(
            message=f"LLM 调用失败: {message}",
            error_code="LLM_ERROR",
            details={"model": model} if model else {}
        )


class ValidationException(VisualizationAIException):
    """数据验证异常"""
    
    def __init__(self, message: str, field: Optional[str] = None):
        super().__init__(
            message=f"验证失败: {message}",
            error_code="VALIDATION_ERROR",
            details={"field": field} if field else {}
        )
