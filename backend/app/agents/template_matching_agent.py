import os
import json
from typing import Dict, Any, List, Optional
from openai import OpenAI
from app.models.template_models import TemplateMatchOutput, TemplateRecommendation
from app.agents.prompts.reranking_prompt import reranking_prompt
from app.utils.vector_store import TemplateVectorStore, MockTemplateVectorStore

class TemplateMatchingAgent:
    def __init__(self, 
                 template_path: str = "app/data/templates/unified_templates.json",
                 vector_store_path: str = "./chroma_db",
                 model_name: str = "deepseek-ai/DeepSeek-V3"):
        """
        模板匹配 Agent
        
        Args:
            template_path: 模板文件路径
            vector_store_path: 向量库存储路径
            model_name: LLM 模型名称
        """
        self.template_path = template_path
        self.model_name = model_name
        
        # 从环境变量获取 SiliconFlow API 配置
        self.api_key = os.getenv("SILICONFLOW_API_KEY")
        self.api_base = os.getenv("SILICONFLOW_API_BASE", "https://api.siliconflow.cn/v1")
        
        # 初始化 LLM 客户端
        if self.api_key:
            self.client = OpenAI(api_key=self.api_key, base_url=self.api_base)
        else:
            print("警告: SILICONFLOW_API_KEY 未找到。LLM 重排序将不可用。")
            self.client = None
        
        # 初始化向量存储
        self._init_vector_store(vector_store_path)
        
        # 加载完整模板数据用于详细信息查询
        with open(template_path, 'r', encoding='utf-8') as f:
            self.templates = {t['id']: t for t in json.load(f)}
    
    def _init_vector_store(self, vector_store_path: str):
        """初始化向量存储"""
        try:
            # 尝试使用真实的向量存储
            if self.api_key:
                self.vector_store = TemplateVectorStore(
                    persist_directory=vector_store_path,
                    template_path=self.template_path
                )
                self.vector_store.initialize()
                print("✅ 向量存储初始化成功")
            else:
                # 降级到 Mock 向量存储
                self.vector_store = MockTemplateVectorStore(
                    persist_directory=vector_store_path,
                    template_path=self.template_path
                )
                self.vector_store.initialize()
        except Exception as e:
            print(f"向量存储初始化失败: {e}，降级到 Mock 模式")
            self.vector_store = MockTemplateVectorStore(
                persist_directory=vector_store_path,
                template_path=self.template_path
            )
            self.vector_store.initialize()
    
    async def run(self, analysis_result: Dict[str, Any], data_features: Optional[Dict] = None) -> Dict[str, Any]:
        """
        执行模板匹配
        
        Args:
            analysis_result: 需求分析结果 (来自 RequirementAnalysisAgent)
            data_features: 数据特征 (可选)，如 {"has_time_field": True, "field_count": 5}
        
        Returns:
            模板匹配结果
        """
        try:
            # Step 1: 向量检索候选模板
            candidates = self._vector_search(analysis_result)
            
            # Step 2: 规则过滤
            filtered_candidates = self._rule_based_filter(candidates, analysis_result, data_features)
            
            # Step 3: LLM 重排序（如果可用）
            if self.client and len(filtered_candidates) > 0:
                result = await self._llm_rerank(analysis_result, filtered_candidates)
            else:
                # 降级：使用简单的分数排序
                result = self._simple_rank(filtered_candidates)
            
            return result
        
        except Exception as e:
            print(f"模板匹配执行错误: {e}")
            return self._fallback_match(analysis_result)
    
    def _vector_search(self, analysis_result: Dict[str, Any], top_k: int = 10) -> List[Dict]:
        """向量检索候选模板"""
        intent = analysis_result.get('intent', 'general')
        entities = analysis_result.get('entities', [])
        
        # 构建检索查询
        query_text = f"{intent} " + " ".join(entities)
        
        # 暂时禁用 filter，因为 ChromaDB 的 metadata 过滤可能有问题
        # 改为在规则过滤阶段处理 task_type 匹配
        filter_dict = None
        
        try:
            candidates = self.vector_store.search(query_text, k=top_k, filter_dict=filter_dict)
            print(f"✅ 向量检索找到 {len(candidates)} 个候选模板")
            if len(candidates) > 0:
                return candidates
            # 如果向量检索结果为空，使用后备策略
            print("⚠️ 向量检索结果为空，使用后备策略")
            return self._backup_search(intent, top_k)
        except Exception as e:
            print(f"向量检索失败: {e}")
            # 异常情况下使用后备策略
            return self._backup_search(intent, top_k)
    
    def _backup_search(self, intent: str, top_k: int = 10) -> List[Dict]:
        """后备检索策略：基于 intent 和 task_type 匹配"""
        print(f"🔍 使用后备检索：intent={intent}")
        candidates = []
        
        for template in self.templates.values():
            task_type = template.get('task_type', 'general')
            chart_type = template.get('chart_type', '')
            
            # 匹配 intent 和 task_type
            if intent == task_type or task_type == 'general':
                candidates.append({
                    'id': template['id'],
                    'score': 0.8 if intent == task_type else 0.5
                })
        
        # 按分数排序，取 top_k
        candidates.sort(key=lambda x: x['score'], reverse=True)
        result = candidates[:top_k]
        print(f"✅ 后备检索找到 {len(result)} 个候选模板")
        return result
    
    def _rule_based_filter(self, 
                           candidates: List[Dict], 
                           analysis_result: Dict[str, Any],
                           data_features: Optional[Dict] = None) -> List[Dict]:
        """基于规则的过滤"""
        intent = analysis_result.get('intent', 'general')
        filtered = []
        
        for candidate in candidates:
            template_id = candidate.get('id')
            template = self.templates.get(template_id)
            
            if not template:
                continue
            
            # 规则 1: 任务类型匹配
            task_type = template.get('task_type', 'general')
            if intent != 'general' and task_type != intent and task_type != 'general':
                continue
            
            # 规则 2: 图表库优先级 (优先推荐 vega-lite，更标准化)
            library = template.get('library', 'd3')
            score_boost = 0.1 if library == 'vega-lite' else 0.0
            
            # 规则 3: 数据字段数量匹配（如果提供了 data_features）
            if data_features:
                required_fields = template.get('data_requirements', {}).get('min_fields', 1)
                actual_fields = data_features.get('field_count', 2)
                if actual_fields < required_fields:
                    continue
            
            # 添加规则分数
            candidate['rule_score'] = candidate.get('score', 0.5) + score_boost
            filtered.append(candidate)
        
        # 按规则分数排序
        filtered.sort(key=lambda x: x.get('rule_score', 0), reverse=True)
        print(f"✅ 规则过滤后剩余 {len(filtered)} 个候选模板")
        return filtered[:5]  # 只保留前5个用于 LLM 重排序
    
    async def _llm_rerank(self, analysis_result: Dict[str, Any], candidates: List[Dict]) -> Dict[str, Any]:
        """使用 LLM 进行重排序"""
        try:
            # 构建候选模板的简化描述
            candidate_list = []
            for c in candidates:
                template = self.templates.get(c['id'])
                if template:
                    candidate_list.append({
                        "id": template['id'],
                        "name": template['name'],
                        "chart_type": template['chart_type'],
                        "task_type": template['task_type'],
                        "library": template['library']
                    })
            
            # 构建 Prompt - 直接从 prompt 模板中获取
            from app.agents.prompts.reranking_prompt import RERANKING_SYSTEM_PROMPT
            
            system_content = RERANKING_SYSTEM_PROMPT.format(
                analysis_result=json.dumps(analysis_result, ensure_ascii=False, indent=2),
                candidate_templates=json.dumps(candidate_list, ensure_ascii=False, indent=2)
            )
            
            # 调用 LLM
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_content},
                    {"role": "user", "content": "请为以下场景推荐最佳模板。"}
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
            
            # 验证结果
            validated = TemplateMatchOutput(**result)
            print(f"✅ LLM 重排序完成，选择模板: {validated.selected_template_id}")
            return validated.dict()
            
        except Exception as e:
            print(f"LLM 重排序失败: {e}，降级到简单排序")
            return self._simple_rank(candidates)
    
    def _simple_rank(self, candidates: List[Dict]) -> Dict[str, Any]:
        """简单的基于分数的排序（降级方案）"""
        if not candidates:
            return self._fallback_match({})
        
        # 按分数排序
        sorted_candidates = sorted(candidates, key=lambda x: x.get('rule_score', x.get('score', 0)), reverse=True)
        
        recommendations = []
        for i, c in enumerate(sorted_candidates[:3]):
            template = self.templates.get(c['id'])
            if template:
                recommendations.append(TemplateRecommendation(
                    template_id=template['id'],
                    template_name=template['name'],
                    chart_type=template['chart_type'],
                    library=template['library'],
                    confidence_score=max(0.5, 1.0 - i * 0.15),
                    reasoning=f"基于向量相似度排名第 {i+1}，task_type={template.get('task_type')}"
                ))
        
        result = TemplateMatchOutput(
            recommendations=recommendations,
            selected_template_id=recommendations[0].template_id if recommendations else "",
            match_strategy="rule_based"
        )
        
        print(f"✅ 简单排序完成，选择模板: {result.selected_template_id}")
        return result.dict()
    
    def _fallback_match(self, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """兜底匹配：返回默认模板"""
        intent = analysis_result.get('intent', 'general')
        
        # 简单的 intent 到 chart_type 映射
        intent_to_chart = {
            'trend': 'line',
            'comparison': 'bar',
            'distribution': 'bar',
            'composition': 'pie',
            'relationship': 'scatter',
            'spatial': 'map',
            'general': 'bar'
        }
        
        target_chart_type = intent_to_chart.get(intent, 'bar')
        
        # 查找第一个匹配的模板
        for template in self.templates.values():
            if template['chart_type'] == target_chart_type:
                recommendation = TemplateRecommendation(
                    template_id=template['id'],
                    template_name=template['name'],
                    chart_type=template['chart_type'],
                    library=template['library'],
                    confidence_score=0.5,
                    reasoning=f"兜底匹配：根据 intent={intent} 选择 {target_chart_type} 类型"
                )
                
                return TemplateMatchOutput(
                    recommendations=[recommendation],
                    selected_template_id=template['id'],
                    match_strategy="fallback"
                ).dict()
        
        # 如果连兜底都找不到，返回第一个模板
        first_template = list(self.templates.values())[0]
        recommendation = TemplateRecommendation(
            template_id=first_template['id'],
            template_name=first_template['name'],
            chart_type=first_template['chart_type'],
            library=first_template['library'],
            confidence_score=0.3,
            reasoning="默认选择"
        )
        
        return TemplateMatchOutput(
            recommendations=[recommendation],
            selected_template_id=first_template['id'],
            match_strategy="fallback"
        ).dict()
