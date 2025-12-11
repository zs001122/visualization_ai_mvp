"""
大模型辅助可视化图表生成系统 - 后端主入口
MVP Version 1.0
"""

import os
from dotenv import load_dotenv

# 加载 .env 配置文件
load_dotenv()
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.api import chart, monitoring, chart_interactive
from app.utils.exceptions import VisualizationAIException
from app.utils.logger import get_logger

logger = get_logger("main")

app = FastAPI(
    title="可视化图表生成系统API",
    description="基于大模型的智能可视化图表生成系统",
    version="1.0.0-MVP"
)

# 配置CORS - 允许前端跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(chart.router, prefix="/api/chart", tags=["chart"])
app.include_router(chart_interactive.router, prefix="/api/interactive", tags=["interactive"])
app.include_router(monitoring.router, prefix="/api/monitoring", tags=["monitoring"])

# 全局异常处理器
@app.exception_handler(VisualizationAIException)
async def visualization_ai_exception_handler(request: Request, exc: VisualizationAIException):
    """处理自定义异常"""
    logger.error(f"处理请求时发生错误: {exc.message}", exc_info=True)
    return JSONResponse(
        status_code=400,
        content={
            "success": False,
            **exc.to_dict()
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """处理通用异常"""
    logger.error(f"未预期的错误: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error_code": "INTERNAL_ERROR",
            "message": "服务器内部错误",
            "details": {"error": str(exc)}
        }
    )

@app.get("/")
async def root():
    """根路径 - 健康检查"""
    return {
        "message": "可视化图表生成系统API",
        "version": "1.0.0-MVP",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """健康检查接口"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
