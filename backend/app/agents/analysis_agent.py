import os
import json
from typing import Dict, Any
from openai import OpenAI
try:
    from langchain_core.output_parsers import PydanticOutputParser
except ImportError:
    from langchain.output_parsers import PydanticOutputParser
from app.models.agent_models import AnalysisOutput
from app.agents.prompts.analysis_prompt import analysis_prompt

class RequirementAnalysisAgent:
    def __init__(self, model_name: str = "deepseek-ai/DeepSeek-V3"):
        # 从环境变量获取 SiliconFlow API 配置
        self.api_key = os.getenv("SILICONFLOW_API_KEY")
        self.api_base = os.getenv("SILICONFLOW_API_BASE", "https://api.siliconflow.cn/v1")
        self.model_name = model_name
        
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key, base_url=self.api_base)
            self.parser = PydanticOutputParser(pydantic_object=AnalysisOutput)
        else:
            print("警告: SILICONFLOW_API_KEY 未找到。运行在模拟模式下。")
            self.client = None

    async def run(self, query: str, data_schema: str) -> Dict[str, Any]:
        """
        执行需求分析
        """
        if not self.client:
            return self._mock_run(query)

        try:
            # 构建了系统和用户提示 - 直接从 prompt 模板中获取
            from app.agents.prompts.analysis_prompt import ANALYSIS_SYSTEM_PROMPT
            
            system_content = ANALYSIS_SYSTEM_PROMPT.format(schema=data_schema)
            user_content = query
            
            # 调用 SiliconFlow API
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_content},
                    {"role": "user", "content": user_content}
                ],
                temperature=0,
                response_format={"type": "json_object"}  # 强制 JSON 输出
            )
            
            # 解析响应
            try:
                content = response.choices[0].message.content.strip()
                if content.startswith("```json"):
                    content = content[7:-3]
                elif content.startswith("```"):
                    content = content[3:-3]
                
                result = json.loads(content)
                # 验证是否符合 Pydantic 模型
                validated = AnalysisOutput(**result)
                return validated.dict()
            except Exception as e:
                print(f"解析错误: {e}。原始响应: {response.choices[0].message.content}")
                return self._mock_run(query)

        except Exception as e:
            print(f"Agent 执行错误: {e}")
            return self._mock_run(query)

    def _mock_run(self, query: str) -> Dict[str, Any]:
        """Mock模式，用于无API Key时的测试"""
        query_lower = query.lower()
        
        if "trend" in query_lower or "over time" in query_lower or "year" in query_lower:
            return AnalysisOutput(
                intent="trend",
                entities=["year", "value"],
                constraints=[],
                reasoning="模拟：检测到趋势关键字。"
            ).dict()
        elif "compare" in query_lower or "comparison" in query_lower:
            return AnalysisOutput(
                intent="comparison",
                entities=["category", "value"],
                constraints=[],
                reasoning="模拟：检测到比较关键字。"
            ).dict()
        elif "distribut" in query_lower:
            return AnalysisOutput(
                intent="distribution",
                entities=["value"],
                constraints=[],
                reasoning="模拟：检测到分布关键字。"
            ).dict()
        else:
            return AnalysisOutput(
                intent="general",
                entities=[],
                constraints=[],
                reasoning="模拟：默认回退。"
            ).dict()
