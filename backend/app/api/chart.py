"""
图表生成API路由
"""

from fastapi import APIRouter, HTTPException, Query
from app.models.request import ChartGenerationRequest
from app.models.response import ChartGenerationResponse, ProcessStep
from app.services.chart_service import ChartGenerationService
from app.services.chart_service_v2 import ChartGenerationServiceV2

router = APIRouter()

# MVP 版本服务
chart_service = ChartGenerationService()

# LangGraph 版本服务
chart_service_v2 = ChartGenerationServiceV2()

@router.post("/generate_chart", response_model=ChartGenerationResponse)
async def generate_chart(request: ChartGenerationRequest):
    """
    生成图表的主接口
    
    Args:
        request: 包含用户查询和数据源的请求对象
        
    Returns:
        ChartGenerationResponse: 包含图表规约和处理步骤的响应
    """
    try:
        # 调用服务层生成图表
        result = await chart_service.generate_chart(
            query=request.query,
            data_source=request.data_source
        )
        return result
    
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

@router.get("/templates")
async def list_templates():
    """获取可用的图表模板列表"""
    templates = chart_service.get_available_templates()
    return {"templates": templates}

@router.get("/data_sources")
async def list_data_sources():
    """获取可用的数据源列表"""
    data_sources = chart_service.get_available_data_sources()
    return {"data_sources": data_sources}


# ========== LangGraph 工作流 API (新版本) ==========

@router.post("/v2/generate_chart", response_model=ChartGenerationResponse)
async def generate_chart_v2(
    request: ChartGenerationRequest,
    enable_workflow: bool = Query(True, description="是否启用 LangGraph 工作流")
):
    """
    使用 LangGraph 工作流生成图表 (V2 版本)
    
    Args:
        request: 包含用户查询和数据源的请求对象
        enable_workflow: 是否启用 LangGraph 工作流 (默认: True)
        
    Returns:
        ChartGenerationResponse: 包含图表规约和处理步骤的响应
    """
    try:
        # 调用 LangGraph 工作流服务
        result = await chart_service_v2.generate_chart(
            query=request.query,
            data_source=request.data_source
        )
        return result
    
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

@router.get("/v2/templates")
async def list_templates_v2():
    """获取可用的图表模板列表 (V2)"""
    templates = chart_service_v2.get_available_templates()
    return {"templates": templates}

@router.get("/v2/data_sources")
async def list_data_sources_v2():
    """获取可用的数据源列表 (V2)"""
    data_sources = chart_service_v2.get_available_data_sources()
    return {"data_sources": data_sources}
