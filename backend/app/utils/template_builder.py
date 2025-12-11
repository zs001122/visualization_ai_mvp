"""
统一模板库构建工具
负责将D3和Vega-Lite模板转换为统一的Schema格式
"""

import json
import uuid
from typing import List, Dict, Any
from pathlib import Path

class TemplateBuilder:
    def __init__(self, d3_path: str, vegalite_path: str, output_path: str):
        self.d3_path = Path(d3_path)
        self.vegalite_path = Path(vegalite_path)
        self.output_path = Path(output_path)
        
    def load_json(self, path: Path) -> List[Dict]:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
            
    def normalize_d3_template(self, template: Dict) -> Dict:
        """标准化D3模板"""
        # 提取图表类型（从名称或描述中推断，这里简化处理）
        chart_type = self._infer_chart_type(template.get('name', ''), template.get('description', ''))
        
        return {
            "id": str(uuid.uuid4()),
            "library": "d3",
            "name": template.get('name', 'Untitled D3 Chart'),
            "chart_type": chart_type,
            "description": template.get('description', ''),
            "task_type": self._infer_task_type(chart_type),
            "code_template": template.get('code', ''),
            "data_requirements": self._extract_d3_data_requirements(template.get('code', '')),
            "match_keywords": self._generate_keywords(template.get('name', ''), template.get('description', ''))
        }

    def normalize_vegalite_template(self, template: Dict) -> Dict:
        """标准化Vega-Lite模板"""
        # 解析Vega-Lite spec以获取更多信息
        try:
            spec = json.loads(template.get('code', '{}'))
            mark = spec.get('mark', '')
            if isinstance(mark, dict):
                mark = mark.get('type', '')
            encoding = spec.get('encoding', {})
        except:
            mark = 'unknown'
            encoding = {}

        chart_type = self._infer_chart_type(template.get('name', ''), template.get('description', ''), mark)

        return {
            "id": str(uuid.uuid4()),
            "library": "vega-lite",
            "name": template.get('name', 'Untitled Vega-Lite Chart'),
            "chart_type": chart_type,
            "description": template.get('description', ''),
            "task_type": self._infer_task_type(chart_type),
            "code_template": template.get('code', ''),
            "data_requirements": self._extract_vegalite_data_requirements(encoding),
            "match_keywords": self._generate_keywords(template.get('name', ''), template.get('description', ''))
        }

    def _infer_chart_type(self, name: str, description: str, mark: str = '') -> str:
        """推断图表类型"""
        text = (name + ' ' + description + ' ' + mark).lower()
        if 'bar' in text or 'column' in text: return 'bar'
        if 'line' in text: return 'line'
        if 'scatter' in text or 'point' in text: return 'scatter'
        if 'pie' in text or 'donut' in text: return 'pie'
        if 'area' in text: return 'area'
        if 'map' in text or 'geo' in text: return 'map'
        if 'network' in text or 'graph' in text or 'force' in text: return 'network'
        return 'other'

    def _infer_task_type(self, chart_type: str) -> str:
        """推断分析任务类型"""
        mapping = {
            'bar': 'comparison',
            'line': 'trend',
            'scatter': 'correlation',
            'pie': 'composition',
            'area': 'trend',
            'map': 'spatial',
            'network': 'relationship',
            'other': 'general'
        }
        return mapping.get(chart_type, 'general')

    def _extract_d3_data_requirements(self, code: str) -> Dict:
        """从D3代码中提取数据要求（简化版）"""
        # D3代码比较灵活，难以精确提取，这里做简单推断
        return {
            "format": "json_array",
            "min_fields": 2
        }

    def _extract_vegalite_data_requirements(self, encoding: Dict) -> Dict:
        """从Vega-Lite encoding中提取数据要求"""
        fields = []
        for channel, config in encoding.items():
            if 'field' in config:
                fields.append({
                    "channel": channel,
                    "type": config.get('type', 'nominal')
                })
        return {
            "format": "json_array",
            "fields": fields
        }

    def _generate_keywords(self, name: str, description: str) -> List[str]:
        """生成匹配关键词"""
        # 简单分词和去重
        text = (name + ' ' + description).lower()
        keywords = set(text.split())
        # 过滤停用词（这里仅作示例）
        stop_words = {'a', 'an', 'the', 'chart', 'of', 'in', 'for', 'with', 'to'}
        return list(keywords - stop_words)

    def build(self):
        """执行构建过程"""
        unified_templates = []
        
        # 处理D3模板
        if self.d3_path.exists():
            d3_data = self.load_json(self.d3_path)
            # D3模板文件结构可能是一个对象，键是模板名，值是内容
            if isinstance(d3_data, dict):
                # 转换为列表格式
                d3_list = []
                for name, content in d3_data.items():
                    # 假设content包含code和description，如果不是，需要适配
                    # 根据之前cat的输出，d3_templates.json似乎是一个对象，key是模板名
                    # 但具体的value结构需要确认。假设value有code字段。
                    # 实际上之前的cat输出显示d3_templates.json是一个对象，key是模板名，value是包含code的对象
                    item = content.copy()
                    item['name'] = name
                    d3_list.append(item)
                d3_data = d3_list
            
            for t in d3_data:
                unified_templates.append(self.normalize_d3_template(t))
                
        # 处理Vega-Lite模板
        if self.vegalite_path.exists():
            vl_data = self.load_json(self.vegalite_path)
            for t in vl_data:
                unified_templates.append(self.normalize_vegalite_template(t))
                
        # 保存结果
        with open(self.output_path, 'w', encoding='utf-8') as f:
            json.dump(unified_templates, f, indent=2, ensure_ascii=False)
            
        print(f"Successfully built unified template library with {len(unified_templates)} templates.")
        print(f"Saved to {self.output_path}")

if __name__ == "__main__":
    builder = TemplateBuilder(
        d3_path="/data/wsx/251208/visualization_ai_mvp/backend/app/data/templates/d3_templates.json",
        vegalite_path="/data/wsx/251208/visualization_ai_mvp/backend/app/data/templates/vegalite_templates.json",
        output_path="/data/wsx/251208/visualization_ai_mvp/backend/app/data/templates/unified_templates.json"
    )
    builder.build()
