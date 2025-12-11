"""
交互式图表生成API - 支持分步骤执行
"""

from fastapi import APIRouter, HTTPException, UploadFile, File
from app.models.request import ChartGenerationRequest
from app.models.response import ChartGenerationResponse, ProcessStep
from app.agents.analysis_agent import RequirementAnalysisAgent
from app.agents.template_matching_agent import TemplateMatchingAgent
from app.agents.data_processing_agent import DataProcessingAgent
from app.agents.chart_generation_agent import ChartGenerationAgent
from pydantic import BaseModel
from typing import Optional, Any, List
import json
import io

router = APIRouter()

# 初始化各个Agent
analysis_agent = RequirementAnalysisAgent()
template_agent = TemplateMatchingAgent()
data_agent = DataProcessingAgent()
chart_agent = ChartGenerationAgent()


class StepRequest(BaseModel):
    """单步执行请求"""
    query: str
    data_source: Optional[str] = None
    previous_output: Optional[dict] = None
    uploaded_data: Optional[list] = None


class StepResponse(BaseModel):
    """单步执行响应"""
    success: bool
    output: Any
    message: Optional[str] = None
    error: Optional[str] = None


@router.post("/step/analysis", response_model=StepResponse)
async def execute_analysis_step(request: StepRequest):
    """
    执行需求分析步骤
    """
    try:
        # 生成数据 schema
        data_schema = "用户数据模式"  # TODO: 从上传数据或现有数据生成
        
        result = await analysis_agent.run(query=request.query, data_schema=data_schema)
        
        return StepResponse(
            success=True,
            output={
                "intent": result.get("intent"),
                "entities": result.get("entities", []),
                "chart_type_suggestions": result.get("suggested_chart_types", []),
                "query": request.query,
            }
        )
    except Exception as e:
        return StepResponse(
            success=False,
            output=None,
            error=str(e)
        )


@router.post("/step/template_matching", response_model=StepResponse)
async def execute_template_matching_step(request: StepRequest):
    """
    执行模板匹配步骤
    """
    try:
        # 从上一步获取需求分析结果
        analysis_result = request.previous_output or {}
        
        result = await template_agent.run(
            analysis_result=analysis_result,
            data_features=None  # TODO: 添加数据特征
        )
        
        # 提取选定的模板信息
        selected_id = result.get("selected_template_id")
        recommendations = result.get("recommendations", [])
        
        # 获取第一个推荐模板的详细信息
        template_info = recommendations[0] if recommendations else {}
        
        return StepResponse(
            success=True,
            output={
                "chart_type": template_info.get("chart_type", "bar"),
                "template_name": template_info.get("template_name", "default_template"),
                "template_id": selected_id,
                "confidence": template_info.get("confidence_score", 0.0),
                "reasoning": template_info.get("reasoning", ""),
                "template": result,  # 保存完整结果
            }
        )
    except Exception as e:
        return StepResponse(
            success=False,
            output=None,
            error=str(e)
        )


@router.post("/step/data_processing", response_model=StepResponse)
async def execute_data_processing_step(request: StepRequest):
    """
    执行数据处理步骤
    """
    try:
        # 从上一步获取模板匹配结果
        template_result = request.previous_output or {}
        
        # 准备图表需求
        chart_requirements = {
            "chart_type": template_result.get("chart_type", "bar"),
            "required_fields": []  # TODO: 从模板提取需求字段
        }
        
        # 执行数据处理
        result = await data_agent.run(
            user_query=request.query,
            data_filename=request.data_source or "literature.json",
            chart_requirements=chart_requirements
        )
        
        # 从 processed_data 中提取数据
        processed_data = result.get("processed_data", {})
        records = processed_data.get("records", []) if processed_data else []
        
        # 提取列名
        columns = list(records[0].keys()) if records else []
        
        # 返回处理结果
        return StepResponse(
            success=True,
            output={
                "row_count": len(records),
                "columns": columns,
                "sample_data": records[:5],  # 前5条样例数据
                "code": result.get("code", ""),
                "data_schema": {"columns": columns, "row_count": len(records)},
                "processed_data": records,  # 保存完整数据用于下一步
            }
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        return StepResponse(
            success=False,
            output=None,
            error=str(e)
        )


@router.post("/step/chart_generation", response_model=StepResponse)
async def execute_chart_generation_step(request: StepRequest):
    """
    执行图表生成步骤
    """
    try:
        # 从上一步获取数据处理结果
        data_result = request.previous_output or {}
        processed_data = data_result.get("processed_data", data_result.get("sample_data", []))
        
        # 获取模板 ID（需要从 session 或重新匹配）
        # TODO: 从模板匹配步骤传递 template_id
        template_id = "default_template"  # 临时默认值
        
        result = await chart_agent.run(
            template_id=template_id,
            processed_data=processed_data,
            user_query=request.query,
            analysis_result=None
        )
        
        return StepResponse(
            success=True,
            output={
                "method": result.get("method", "rule-based"),
                "chart_spec": result.get("vega_lite_spec"),
                "reasoning": result.get("reasoning", ""),
            }
        )
    except Exception as e:
        return StepResponse(
            success=False,
            output=None,
            error=str(e)
        )


@router.post("/upload_data")
async def upload_data(file: UploadFile = File(...)):
    """
    上传数据文件
    """
    try:
        content = await file.read()
        filename = file.filename or "uploaded_data"
        
        # 解析文件
        if filename.endswith('.json'):
            data = json.loads(content.decode('utf-8'))
            if not isinstance(data, list):
                data = [data]
        elif filename.endswith('.csv'):
            # 简单的 CSV 解析
            lines = content.decode('utf-8').split('\n')
            if not lines:
                raise HTTPException(status_code=400, detail="CSV 文件为空")
            
            headers = [h.strip() for h in lines[0].split(',')]
            data = []
            for line in lines[1:]:
                if line.strip():
                    values = [v.strip() for v in line.split(',')]
                    if len(values) == len(headers):
                        data.append(dict(zip(headers, values)))
        else:
            raise HTTPException(status_code=400, detail="不支持的文件格式")
        
        return {
            "success": True,
            "filename": filename,
            "row_count": len(data),
            "columns": list(data[0].keys()) if data else [],
            "sample": data[:5]
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"文件上传失败: {str(e)}")
