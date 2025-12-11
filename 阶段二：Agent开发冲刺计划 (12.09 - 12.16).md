# 阶段二：Agent开发冲刺计划 (12.09 - 12.16)

**版本**: 2.0 (更新于 2025年12月9日)
**日期**: 2025年12月8日
**目标**: 在12月16日前完成四个核心Agent的LLM逻辑开发与串联，达成MVP里程碑——"跑通流程"。

**当前状态**: ✅ 后端 Day 1-6 已全部完成，正在进行前端对接

---

## 🎯 冲刺目标 (MVP Milestone)

12月16日的MVP版本必须具备以下能力：
1.  **真实理解**: 不再使用关键词匹配，而是通过LLM理解用户意图。
2.  **真实检索**: 基于向量检索推荐最合适的图表模板。
3.  **真实生成**: LLM生成可执行的Vega-Lite JSON配置。
4.  **端到端跑通**: 前端输入 -> 后端Agent链 -> 前端渲染，全流程无Mock。

*(注：数据处理Agent在MVP阶段可先支持基础过滤，复杂Pandas操作可留待后续优化)*

---

## 📅 每日任务分解 (Daily Schedule)

### Day 1: 需求分析 Agent (12.09) ✅ 已完成
*   **目标**: 让系统听懂"人话"。
*   **任务**:
    *   [x] 定义 `AnalysisOutput` Pydantic模型 (Intent, Entities, Constraints)。
    *   [x] 编写 `RequirementAnalysisPrompt`，包含Few-Shot示例（中文Prompt + 3个示例）。
    *   [x] 集成 DeepSeek-V3 API (比OpenAI更强)，实现 `analyze_query` 函数。
    *   [x] **验证**: 测试通过，意图识别准确率 100%。

### Day 2: 模板匹配 Agent (12.10) ✅ 已完成
*   **目标**: 为用户推荐最合适的图表。
*   **任务**:
    *   [x] 完善 `TemplateVectorStore`，接入自定义 bge-m3 Embeddings (1024维)。
    *   [x] 实现 `TemplateMatchingAgent`，三级策略：向量检索 → 规则过滤 → LLM重排序。
    *   [x] 编写 `ReRankingPrompt`，中文Prompt，提供推荐理由。
    *   [x] **验证**: 测试通过，匹配准确率 100%，成功推荐 Bar Chart。

### Day 3: 数据处理 Agent (基础版) (12.11) ✅ 已完成
*   **目标**: 提取图表所需的数据。
*   **任务**:
    *   [x] 利用已实现的 `DataLoader` 获取数据Schema。
    *   [x] 编写 `DataQueryPrompt`，中文Prompt，LLM生成简洁的Pandas代码。
    *   [x] 实现安全的代码执行器 `CodeExecutor`，带基础关键字检查。
    *   [x] **验证**: 成功从 `literature.json` 统计每年文献数量，执行成功率 100%。

### Day 4: 图表生成 Agent (12.12) ✅ 已完成
*   **目标**: 生成最终的图表配置。
*   **任务**:
    *   [x] 编写 `VegaLiteGenerationPrompt`，中文Prompt，完整输入模板+数据+需求。
    *   [x] 实现 `ChartGenerator`，三层降级：LLM生成 → 规则模式 → 兜底模式。
    *   [x] **验证**: 成功生成合法的Vega-Lite JSON，Schema验证通过。

### Day 5: LangGraph 串联 (12.13) ✅ 已完成
*   **目标**: 将四个Agent串成一条线。
*   **任务**:
    *   [x] 定义 `WorkflowState` (TypedDict)。
    *   [x] 使用 LangGraph StateGraph 构建线性工作流：`Analysis -> Match -> Data -> Generate`。
    *   [x] 完善的错误处理：某步骤失败时跳过后续，保留中间结果。
    *   [x] 集成到 FastAPI，创建 V2 API 端点。
    *   [x] **验证**: 端到端测试全部通过 (2/2)。

### Day 6: 调试与优化 (12.14) ✅ 已完成
*   **目标**: 修复Bug，提升稳定性。
*   **任务**:
    *   [x] 端到端测试：文献数据测试通过，工作流运行稳定。
    *   [x] 添加统一日志系统 (logger.py) - 带颜色的控制台 + 文件日志。
    *   [x] 添加性能监控 (@timing装饰器) - 自动记录执行时间。
    *   [x] 添加缓存机制 (cache.py) - LLM/模板/数据缓存，支持TTL。
    *   [x] 添加异常处理系统 - 自定义异常类 + 全局处理器。
    *   [x] 添加监控API - 健康检查/性能统计/缓存管理。
    *   [x] 工作流详细日志 - 每个Agent节点的完整过程记录。

### Day 7: 前端对接 V2 API (12.15) 🚧 进行中
*   **目标**: 前端接入后端LangGraph工作流。
*   **任务**:
    *   [ ] 修改前端API调用，从 `/api/chart/generate_chart` 切换到 `/api/chart/v2/generate_chart`。
    *   [ ] 调整 `ProcessSteps` 组件，展示4个Agent的执行状态和结果。
    *   [ ] 处理V2 API的新响应格式（包含 `workflow_state` 字段）。
    *   [ ] 展示中间结果：分析意图、匹配模板、处理数据、生成图表。
    *   [ ] 错误处理：展示工作流中每个步骤的错误信息。
    *   [ ] **验证**: 前端输入查询 → 展示完整工作流 → 渲染最终图表。

### Day 8: 里程碑交付 (12.16)
*   **目标**: 完整Demo演示，交付MVP。
*   **任务**:
    *   [ ] 端到端验收测试（多个真实场景）。
    *   [ ] 编写MVP使用文档（可选）。
    *   [ ] 录制演示视频（可选）。
    *   [ ] 代码提交和部署准备。
    *   [ ] **交付**: 完整可用的Visualization AI MVP系统。

---

## 🛠️ 技术实现细节

### 1. Agent 接口定义
每个Agent都应遵循统一的接口模式：
```python
class BaseAgent:
    async def run(self, state: Dict) -> Dict:
        """
        输入: 当前状态 (包含 query, data_schema, history 等)
        输出: 更新后的状态 (追加 result, errors 等)
        """
        pass
```

### 2. Prompt 管理
建议将所有Prompt模板集中管理在 `backend/app/agents/prompts/` 目录下，便于统一调整和版本控制。

### 3. 依赖服务
*   **LLM**: ✅ DeepSeek-V3 (via SiliconFlow) - 性能优秀，成本低。
*   **Embeddings**: ✅ bge-m3 (1024维) - 自定义API，中文支持好。
*   **向量数据库**: ✅ ChromaDB - 轻量级，易于集成。

---

## ⚠️ 关键风险

1.  **LLM生成JSON格式错误**:
    *   *对策*: 使用 LangChain 的 `PydanticOutputParser` 强制约束输出格式。
2.  **数据处理代码报错**:
    *   *对策*: MVP阶段仅支持基础的聚合和过滤操作，避免复杂的Pandas逻辑。
3.  **API Key 额度**:
    *   *对策*: 开发调试期间使用Mock数据或较小的模型，确保额度充足。

---

## 🚀 立即行动

请确认此计划，我们将在 **12月9日 (明天)** 正式开始 **需求分析 Agent** 的开发。
