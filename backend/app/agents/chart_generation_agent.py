"""
图表生成 Agent
负责将处理后的数据注入到选定的 Vega-Lite 模板中，生成最终的可视化配置
"""

import json
import os
from typing import Dict, Any, Optional, List
from openai import OpenAI
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

from app.agents.prompts.chart_generation_prompt import CHART_GENERATION_SYSTEM_PROMPT


class ChartGenerationAgent:
    def __init__(self):
        # 加载模板库 - 使用统一模板文件
        template_path = "app/data/templates/unified_templates.json"
        with open(template_path, 'r', encoding='utf-8') as f:
            templates = json.load(f)
            # 使用模板的 ID 作为键
            self.templates = {t['id']: t for t in templates}
        
        # 初始化 LLM 客户端
        self._init_llm_client()
    
    def _init_llm_client(self):
        """初始化 LLM 客户端"""
        # 初始化 LLM 客户端
        api_key = os.getenv('SILICONFLOW_API_KEY')
        api_base = os.getenv('SILICONFLOW_API_BASE', 'https://api.siliconflow.cn/v1')
        
        if api_key:
            self.client = OpenAI(api_key=api_key, base_url=api_base)
            self.model_name = "deepseek-ai/DeepSeek-V3"
        else:
            print("警告: SILICONFLOW_API_KEY 未找到。图表生成将使用规则模式。")
            self.client = None
    
    async def run(
        self, 
        template_id: str,
        processed_data: List[Dict[str, Any]],
        user_query: str,
        analysis_result: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        生成图表配置
        
        Args:
            template_id: 选定的模板 ID
            processed_data: 处理后的数据（JSON records 格式）
            user_query: 用户的原始查询
            analysis_result: 需求分析结果（可选）
        
        Returns:
            包含 vega_lite_spec 和 reasoning 的字典
        """
        # 1. 获取模板
        template = self.templates.get(template_id)
        if not template:
            return self._fallback_chart(processed_data, user_query)
        
        # 2. 如果是 Vega-Lite 模板且有 LLM，使用 LLM 生成
        if template['library'] == 'vega-lite' and self.client:
            try:
                result = await self._llm_generate(template, processed_data, user_query, analysis_result)
                return result
            except Exception as e:
                print(f"LLM 图表生成失败: {e}，降级到规则模式")
        
        # 3. 降级：使用规则模式
        return self._rule_based_generate(template, processed_data, user_query)
    
    async def _llm_generate(
        self,
        template: Dict,
        processed_data: List[Dict],
        user_query: str,
        analysis_result: Optional[Dict]
    ) -> Dict[str, Any]:
        """使用 LLM 生成图表配置"""
        
        # 解析模板代码 - unified_templates.json 使用 code_template
        template_code = template.get('code_template', template.get('code', '{}'))
        if isinstance(template_code, str):
            try:
                template_spec = json.loads(template_code)
            except:
                template_spec = {"mark": template.get('chart_type', 'bar')}
        else:
            template_spec = template_code
        
        # 构建 Prompt
        system_content = CHART_GENERATION_SYSTEM_PROMPT.format()
        
        user_content = f"""请为以下场景生成 Vega-Lite 图表配置：

**用户查询**: {user_query}

**选定模板**: {template['name']} ({template['chart_type']})

**模板代码**:
```json
{json.dumps(template_spec, indent=2, ensure_ascii=False)}
```

**处理后的数据** ({len(processed_data)} 行):
```json
{json.dumps(processed_data[:10], indent=2, ensure_ascii=False)}
{"... (还有 " + str(len(processed_data) - 10) + " 行)" if len(processed_data) > 10 else ""}
```

**数据字段**: {list(processed_data[0].keys()) if processed_data else []}

请生成完整的 Vega-Lite 配置。"""

        # 调用 LLM
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": system_content},
                {"role": "user", "content": user_content}
            ],
            temperature=0,
            response_format={"type": "json_object"}
        )
        
        # 解析响应
        content = response.choices[0].message.content.strip()
        if content.startswith("```json"):
            content = content[7:-3]
        elif content.startswith("```"):
            content = content[3:-3]
        
        result = json.loads(content)
        
        return {
            "spec": result.get('spec', {}),
            "vega_lite_spec": result.get('spec', {}),  # 保留兼容性
            "reasoning": result.get('reasoning', 'LLM 生成'),
            "generation_method": "llm"
        }
    
    def _rule_based_generate(
        self,
        template: Dict,
        processed_data: List[Dict],
        user_query: str
    ) -> Dict[str, Any]:
        """使用规则生成图表配置"""
        
        if not processed_data:
            return self._fallback_chart(processed_data, user_query)
        
        # 解析模板代码 - unified_templates.json 使用 code_template
        template_code = template.get('code_template', template.get('code', '{}'))
        if isinstance(template_code, str):
            try:
                template_spec = json.loads(template_code)
            except:
                template_spec = self._create_simple_spec(template.get('chart_type', 'bar'))
        else:
            template_spec = template_code
        
        # 获取数据字段
        data_fields = list(processed_data[0].keys()) if processed_data else []
        
        # 简单的字段映射规则
        x_field = None
        y_field = None
        
        # 尝试找到合适的 x 字段（通常是类别或时间）
        for field in data_fields:
            if field in ['year', 'date', 'time', 'month', 'day']:
                x_field = field
                break
            elif field in ['category', 'name', 'label', 'type']:
                x_field = field
                break
        
        # 尝试找到合适的 y 字段（通常是数值）
        for field in data_fields:
            if field in ['count', 'value', 'amount', 'price', 'total']:
                y_field = field
                break
        
        # 如果没找到，使用前两个字段
        if not x_field and len(data_fields) > 0:
            x_field = data_fields[0]
        if not y_field and len(data_fields) > 1:
            y_field = data_fields[1]
        
        # 构建 Vega-Lite 规范
        spec = {
            "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
            "title": user_query[:50] if len(user_query) > 50 else user_query,
            "data": {"values": processed_data},
            "mark": template['chart_type'],
            "encoding": {}
        }
        
        # 添加 encoding
        if x_field:
            x_type = self._infer_field_type(x_field, processed_data[0].get(x_field))
            spec["encoding"]["x"] = {
                "field": x_field,
                "type": x_type,
                "title": x_field
            }
        
        if y_field:
            y_type = self._infer_field_type(y_field, processed_data[0].get(y_field))
            spec["encoding"]["y"] = {
                "field": y_field,
                "type": y_type,
                "title": y_field
            }
        
        return {
            "spec": spec,
            "vega_lite_spec": spec,  # 保留兼容性
            "reasoning": f"规则生成：映射 {x_field} → x, {y_field} → y",
            "generation_method": "rule_based"
        }
    
    def _create_simple_spec(self, chart_type: str) -> Dict:
        """创建简单的图表规范"""
        return {
            "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
            "mark": chart_type
        }
    
    def _infer_field_type(self, field_name: str, sample_value: Any) -> str:
        """推断字段类型"""
        # 基于字段名推断
        if field_name in ['year', 'date', 'time', 'month', 'day']:
            return "temporal"
        elif field_name in ['category', 'name', 'label', 'type', 'group']:
            return "nominal"
        
        # 基于值推断
        if isinstance(sample_value, (int, float)):
            return "quantitative"
        elif isinstance(sample_value, str):
            return "nominal"
        
        return "nominal"  # 默认
    
    def _fallback_chart(self, processed_data: List[Dict], user_query: str) -> Dict[str, Any]:
        """兜底图表：创建一个基本的柱状图"""
        if not processed_data:
            spec = {
                "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
                "title": "无数据",
                "data": {"values": []},
                "mark": "bar"
            }
        else:
            # 使用前两个字段创建简单图表
            fields = list(processed_data[0].keys())
            spec = {
                "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
                "title": user_query[:50],
                "data": {"values": processed_data},
                "mark": "bar",
                "encoding": {
                    "x": {"field": fields[0], "type": "nominal"},
                    "y": {"field": fields[1] if len(fields) > 1 else fields[0], "type": "quantitative"}
                }
            }
        
        return {
            "spec": spec,
            "vega_lite_spec": spec,  # 保留兼容性
            "reasoning": "使用兜底配置生成基本柱状图",
            "generation_method": "fallback"
        }
