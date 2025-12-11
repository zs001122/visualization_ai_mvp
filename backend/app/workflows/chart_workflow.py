"""
LangGraph 工作流编排 - 串联 4 个 Agent
需求分析 → 模板匹配 → 数据处理 → 图表生成
"""
import json
from typing import TypedDict, Annotated, Sequence
from langgraph.graph import Graph, StateGraph, END
from langchain_core.messages import BaseMessage

from app.agents.analysis_agent import RequirementAnalysisAgent
from app.agents.template_matching_agent import TemplateMatchingAgent
from app.agents.data_processing_agent import DataProcessingAgent
from app.agents.chart_generation_agent import ChartGenerationAgent
from app.utils.data_loader import DataLoader
from app.utils.logger import get_logger
from app.utils.performance import timing, Timer

logger = get_logger("workflow")


# 定义工作流状态
class WorkflowState(TypedDict):
    """工作流状态，在各个 Agent 之间传递"""
    # 输入
    user_query: str
    data_filename: str
    
    # Step 1: 需求分析结果
    analysis_result: dict
    
    # Step 2: 模板匹配结果
    template_result: dict
    selected_template_id: str
    
    # Step 3: 数据处理结果
    data_result: dict
    processed_data: list
    
    # Step 4: 图表生成结果
    chart_result: dict
    vega_spec: dict
    
    # 错误处理
    error: str
    current_step: str


class ChartWorkflow:
    """图表生成工作流编排器"""
    
    def __init__(self):
        """初始化所有 Agent 和数据加载器"""
        self.analysis_agent = RequirementAnalysisAgent()
        self.template_agent = TemplateMatchingAgent()
        self.data_agent = DataProcessingAgent()
        self.chart_agent = ChartGenerationAgent()
        self.data_loader = DataLoader("app/data/datasets")
        
        # 构建工作流图
        self.workflow = self._build_workflow()
    
    def _build_workflow(self) -> StateGraph:
        """构建 LangGraph 工作流"""
        
        # 创建状态图
        workflow = StateGraph(WorkflowState)
        
        # 添加节点
        workflow.add_node("analyze", self._analyze_node)
        workflow.add_node("match_template", self._match_template_node)
        workflow.add_node("process_data", self._process_data_node)
        workflow.add_node("generate_chart", self._generate_chart_node)
        
        # 定义边（工作流路径）
        workflow.set_entry_point("analyze")
        workflow.add_edge("analyze", "match_template")
        workflow.add_edge("match_template", "process_data")
        workflow.add_edge("process_data", "generate_chart")
        workflow.add_edge("generate_chart", END)
        
        # 编译工作流
        return workflow.compile()
    
    async def _analyze_node(self, state: WorkflowState) -> WorkflowState:
        """节点 1: 需求分析"""
        print(f"\n{'='*80}")
        print("Step 1/4: 需求分析 Agent")
        print(f"{'='*80}")
        
        try:
            state["current_step"] = "analyze"
            logger.info("=" * 50)
            logger.info("开始执行: 需求分析 Agent")
            logger.info(f"用户查询: {state['user_query']}")
            
            # 加载数据 Schema
            logger.debug(f"加载数据文件: {state['data_filename']}")
            df = self.data_loader.load_data(state["data_filename"])
            schema = self.data_loader.get_schema(df)
            schema_str = json.dumps(schema, ensure_ascii=False)
            logger.debug(f"数据 Schema: {schema_str[:200]}...")  # 只显示前200字符
            
            # 调用需求分析 Agent
            logger.info("调用 LLM 进行需求分析...")
            analysis_result = await self.analysis_agent.run(
                query=state["user_query"],
                data_schema=schema_str
            )
            
            state["analysis_result"] = analysis_result
            
            logger.info(f"✅ 分析结果 - 意图: {analysis_result['intent']}")
            logger.info(f"✅ 分析结果 - 实体: {analysis_result['entities']}")
            logger.info(f"✅ 分析结果 - 约束: {analysis_result['constraints']}")
            
            print(f"✅ 意图: {analysis_result['intent']}")
            print(f"✅ 实体: {analysis_result['entities']}")
            print(f"✅ 约束: {analysis_result['constraints']}")
            
        except Exception as e:
            state["error"] = f"需求分析失败: {str(e)}"
            logger.error(f"❌ 需求分析失败: {str(e)}", exc_info=True)
            print(f"❌ 错误: {state['error']}")
        
        return state
    
    async def _match_template_node(self, state: WorkflowState) -> WorkflowState:
        """节点 2: 模板匹配"""
        print(f"\n{'='*80}")
        print("Step 2/4: 模板匹配 Agent")
        print(f"{'='*80}")
        
        # 检查是否有错误，如果有则跳过
        if state.get("error"):
            logger.warning("⚠️  由于上一步骤失败，跳过模板匹配")
            print(f"⚠️  由于上一步骤失败，跳过模板匹配")
            return state
        
        try:
            state["current_step"] = "match_template"
            logger.info("=" * 50)
            logger.info("开始执行: 模板匹配 Agent")
            logger.info(f"意图: {state['analysis_result']['intent']}")
            
            # 调用模板匹配 Agent
            logger.info("调用向量检索 + LLM 重排序...")
            template_result = await self.template_agent.run(
                analysis_result=state["analysis_result"],
                data_features={"user_query": state["user_query"]}
            )
            
            state["template_result"] = template_result
            state["selected_template_id"] = template_result["selected_template_id"]
            
            logger.info(f"✅ 匹配策略: {template_result['match_strategy']}")
            logger.info(f"✅ 选择模板 ID: {template_result['selected_template_id']}")
            
            print(f"✅ 策略: {template_result['match_strategy']}")
            print(f"✅ 选择模板: {template_result['selected_template_id']}")
            
            if template_result.get('recommendations'):
                top = template_result['recommendations'][0]
                print(f"✅ 推荐: {top['template_name']} ({top['chart_type']})")
                print(f"✅ 置信度: {top['confidence_score']:.2f}")
            
        except Exception as e:
            state["error"] = f"模板匹配失败: {str(e)}"
            logger.error(f"❌ 模板匹配失败: {str(e)}", exc_info=True)
            print(f"❌ 错误: {state['error']}")
        
        return state
    
    async def _process_data_node(self, state: WorkflowState) -> WorkflowState:
        """节点 3: 数据处理"""
        print(f"\n{'='*80}")
        print("Step 3/4: 数据处理 Agent")
        print(f"{'='*80}")
        
        # 检查是否有错误，如果有则跳过
        if state.get("error"):
            logger.warning("⚠️  由于上一步骤失败，跳过数据处理")
            print(f"⚠️  由于上一步骤失败，跳过数据处理")
            return state
        
        try:
            state["current_step"] = "process_data"
            logger.info("=" * 50)
            logger.info("开始执行: 数据处理 Agent")
            
            # 构建图表需求
            chart_requirements = {
                "chart_type": state["template_result"]["recommendations"][0]["chart_type"] 
                    if state["template_result"].get("recommendations") else "bar",
                "required_fields": state["analysis_result"]["entities"]
            }
            logger.info(f"图表需求: {chart_requirements}")
            
            # 调用数据处理 Agent
            logger.info("调用 LLM 生成数据处理代码...")
            data_result = await self.data_agent.run(
                user_query=state["user_query"],
                data_filename=state["data_filename"],
                chart_requirements=chart_requirements
            )
            
            state["data_result"] = data_result
            
            if data_result["execution_status"] == "success" and data_result.get("processed_data"):
                state["processed_data"] = data_result["processed_data"]["records"]
                logger.info(f"✅ 执行状态: {data_result['execution_status']}")
                logger.info(f"✅ 处理后数据行数: {len(state['processed_data'])}")
                logger.debug(f"生成的代码:\n{data_result['code']}")
                print(f"✅ 状态: {data_result['execution_status']}")
                print(f"✅ 数据行数: {len(state['processed_data'])}")
                print(f"✅ 代码: {data_result['code']}")
            else:
                state["error"] = f"数据处理失败: {data_result.get('error_message', 'Unknown')}"
                logger.error(f"❌ 数据处理失败: {state['error']}")
                print(f"❌ 错误: {state['error']}")
            
        except Exception as e:
            state["error"] = f"数据处理异常: {str(e)}"
            logger.error(f"❌ 数据处理异常: {str(e)}", exc_info=True)
            print(f"❌ 错误: {state['error']}")
        
        return state
    
    async def _generate_chart_node(self, state: WorkflowState) -> WorkflowState:
        """节点 4: 图表生成"""
        print(f"\n{'='*80}")
        print("Step 4/4: 图表生成 Agent")
        print(f"{'='*80}")
        
        # 检查是否有错误，如果有则跳过
        if state.get("error"):
            logger.warning("⚠️  由于上一步骤失败，跳过图表生成")
            print(f"⚠️  由于上一步骤失败，跳过图表生成")
            return state
        
        try:
            state["current_step"] = "generate_chart"
            logger.info("=" * 50)
            logger.info("开始执行: 图表生成 Agent")
            logger.info(f"模板 ID: {state['selected_template_id']}")
            
            # 调用图表生成 Agent
            logger.info("调用 LLM 生成 Vega-Lite 规范...")
            chart_result = await self.chart_agent.run(
                template_id=state["selected_template_id"],
                processed_data=state["processed_data"],
                user_query=state["user_query"],
                analysis_result=state["analysis_result"]
            )
            
            state["chart_result"] = chart_result
            
            if "spec" in chart_result:
                state["vega_spec"] = chart_result["spec"]
                logger.info(f"✅ 生成方法: {chart_result.get('generation_method', 'N/A')}")
                logger.info(f"✅ 图表规范大小: {len(str(chart_result['spec']))} 字符")
                logger.debug(f"推理说明: {chart_result.get('reasoning', 'N/A')[:200]}...")
                print(f"✅ 生成方法: {chart_result.get('generation_method', 'N/A')}")
                print(f"✅ 说明: {chart_result.get('reasoning', 'N/A')[:150]}...")
                print(f"✅ 数据行数: {len(chart_result['spec'].get('data', {}).get('values', []))}")
            else:
                state["error"] = "图表生成失败: 未生成有效的 Vega-Lite 规范"
                logger.error(f"❌ 图表生成失败: {state['error']}")
                print(f"❌ 错误: {state['error']}")
            
        except Exception as e:
            state["error"] = f"图表生成异常: {str(e)}"
            logger.error(f"❌ 图表生成异常: {str(e)}", exc_info=True)
            print(f"❌ 错误: {state['error']}")
        
        return state
    
    @timing("workflow.run")
    async def run(self, user_query: str, data_filename: str) -> dict:
        """
        运行完整的图表生成工作流
        
        Args:
            user_query: 用户查询
            data_filename: 数据文件名
            
        Returns:
            包含完整工作流结果的字典
        """
        logger.info(f"启动工作流 - 查询: {user_query}, 数据源: {data_filename}")
        print(f"\n{'='*80}")
        print("🚀 启动图表生成工作流")
        print(f"{'='*80}")
        print(f"🎯 用户查询: {user_query}")
        print(f"📁 数据源: {data_filename}")
        
        # 初始化状态
        initial_state: WorkflowState = {
            "user_query": user_query,
            "data_filename": data_filename,
            "analysis_result": {},
            "template_result": {},
            "selected_template_id": "",
            "data_result": {},
            "processed_data": [],
            "chart_result": {},
            "vega_spec": {},
            "error": "",
            "current_step": ""
        }
        
        # 运行工作流
        final_state = await self.workflow.ainvoke(initial_state)
        
        # 打印总结
        print(f"\n{'='*80}")
        print("📊 工作流执行完成")
        print(f"{'='*80}")
        
        if final_state.get("error"):
            print(f"❌ 状态: 失败")
            print(f"❌ 错误: {final_state['error']}")
            print(f"❌ 失败阶段: {final_state['current_step']}")
        else:
            print(f"✅ 状态: 成功")
            print(f"✅ 意图: {final_state['analysis_result'].get('intent', 'N/A')}")
            print(f"✅ 图表类型: {final_state['template_result'].get('recommendations', [{}])[0].get('chart_type', 'N/A')}")
            print(f"✅ 数据行数: {len(final_state.get('processed_data', []))}")
            print(f"✅ 生成方法: {final_state['chart_result'].get('generation_method', 'N/A')}")
        
        # 返回结果
        return {
            "success": not bool(final_state.get("error")),
            "error": final_state.get("error", ""),
            "user_query": user_query,
            "analysis": final_state.get("analysis_result", {}),
            "template": final_state.get("template_result", {}),
            "data": {
                "status": final_state.get("data_result", {}).get("execution_status", ""),
                "row_count": len(final_state.get("processed_data", [])),
                "code": final_state.get("data_result", {}).get("code", "")
            },
            "chart": {
                "method": final_state.get("chart_result", {}).get("generation_method", ""),
                "spec": final_state.get("vega_spec", {}),
                "reasoning": final_state.get("chart_result", {}).get("reasoning", "")
            }
        }
