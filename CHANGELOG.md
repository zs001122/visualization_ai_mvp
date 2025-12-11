# Visualization AI MVP - 开发日志

## Day 6 (2025-12-09) - 调试与优化 ✅

### 🎯 核心目标
完善系统的日志、错误处理、缓存和性能监控

### ✅ 完成内容

#### 1. 统一日志系统
- **文件**: `backend/app/utils/logger.py`
- **功能**:
  - 带颜色的控制台输出（DEBUG=青色、INFO=绿色、WARNING=黄色、ERROR=红色）
  - 文件日志自动轮转（按天）
  - 统一的日志格式：`时间 | 级别 | 模块 | 消息`
  - 全局日志记录器，支持子模块
  - 日志文件位置：`backend/logs/app_YYYYMMDD.log`

#### 2. 详细的工作流日志
- **增强**: `backend/app/workflows/chart_workflow.py`
- **每个 Agent 节点记录**:
  - **需求分析**: 用户查询、数据 Schema、LLM 调用状态、分析结果
  - **模板匹配**: 意图信息、向量检索过程、匹配策略、选中模板
  - **数据处理**: 图表需求、生成的代码、执行状态、处理后数据
  - **图表生成**: 模板 ID、LLM 生成过程、生成方法、规范大小
- **日志级别**:
  - INFO: 关键流程节点
  - DEBUG: 详细信息（Schema、代码等）
  - WARNING: 步骤跳过
  - ERROR: 错误和异常（带 stack trace）

#### 3. 性能监控系统
- **文件**: `backend/app/utils/performance.py`
- **功能**:
  - `@timing()` 装饰器 - 自动记录函数执行时间
  - `Timer` 上下文管理器
  - 性能指标收集：调用次数、总耗时、平均/最小/最大耗时
  - 全局 `monitor` 实例
  - 支持同步和异步函数

#### 4. 缓存机制
- **文件**: `backend/app/utils/cache.py`
- **功能**:
  - `SimpleCache` 类 - 内存缓存
  - TTL 过期机制
  - `@cached()` 装饰器
  - 缓存统计（总数、有效、过期）
- **三个全局缓存实例**:
  - `llm_cache` - LLM 响应缓存（1小时）
  - `template_cache` - 模板缓存（24小时）
  - `data_cache` - 数据缓存（30分钟）

#### 5. 异常处理系统
- **文件**: `backend/app/utils/exceptions.py`
- **自定义异常类**:
  - `VisualizationAIException` - 基础异常类
  - `AgentException` - Agent 执行异常
  - `DataLoadException` - 数据加载异常
  - `TemplateNotFoundException` - 模板未找到
  - `LLMException` - LLM 调用异常
  - `ValidationException` - 数据验证异常
- **全局异常处理器**: 集成到 FastAPI `main.py`

#### 6. 监控 API
- **文件**: `backend/app/api/monitoring.py`
- **端点**:
  - `GET /api/monitoring/health` - 健康检查
  - `GET /api/monitoring/performance` - 性能统计
  - `POST /api/monitoring/performance/reset` - 重置性能统计
  - `GET /api/monitoring/cache` - 缓存统计
  - `POST /api/monitoring/cache/clear` - 清空所有缓存
  - `POST /api/monitoring/cache/clear/{cache_type}` - 清空指定缓存

#### 7. 测试验证
- **文件**: `backend/test_day6_optimizations.py`
- **测试结果**: ✅ 全部通过
  - 日志系统测试 ✅
  - 性能监控装饰器测试 ✅
  - 健康检查 API ✅
  - 工作流执行（日志正常记录）✅

### 🔧 技术亮点

1. **可观测性提升**
   - 完整的日志记录（文件 + 控制台）
   - 性能监控（自动统计执行时间）
   - 监控 API（实时查看系统状态）

2. **稳定性提升**
   - 统一的异常处理机制
   - 用户友好的错误响应
   - 详细的错误追踪（stack trace）

3. **性能优化**
   - 缓存机制减少重复计算
   - TTL 自动过期
   - 可配置的缓存策略

4. **运维友好**
   - 监控 API 便于查看系统状态
   - 日志文件自动轮转
   - 彩色控制台输出易于调试

### 📝 关键文件列表

```
backend/
├── app/
│   ├── utils/
│   │   ├── logger.py           # ✨ 统一日志系统
│   │   ├── performance.py      # ✨ 性能监控
│   │   ├── cache.py            # ✨ 缓存机制
│   │   └── exceptions.py       # ✨ 异常处理
│   ├── api/
│   │   └── monitoring.py       # ✨ 监控 API
│   ├── workflows/
│   │   └── chart_workflow.py   # 🔄 增强日志
│   └── main.py                 # 🔄 全局异常处理器
├── logs/
│   └── app_YYYYMMDD.log        # 📄 日志文件
└── test_day6_optimizations.py  # ✅ 优化测试
```

### 📊 优化效果

| 优化项 | 实现方式 | 状态 |
|--------|----------|------|
| 日志记录 | 文件 + 控制台 | ✅ |
| 性能监控 | @timing装饰器 | ✅ |
| 缓存机制 | 内存缓存 + TTL | ✅ |
| 异常处理 | 全局处理器 | ✅ |
| 监控 API | RESTful接口 | ✅ |
| 工作流日志 | 详细过程记录 | ✅ |

### 🎯 日志示例

```
2025-12-09 11:42:23 | INFO | visualization_ai.workflow | 启动工作流 - 查询: 展示过去几年的文献发表趋势, 数据源: literature.json
2025-12-09 11:42:23 | INFO | visualization_ai.workflow | ==================================================
2025-12-09 11:42:23 | INFO | visualization_ai.workflow | 开始执行: 需求分析 Agent
2025-12-09 11:42:23 | INFO | visualization_ai.workflow | 用户查询: 展示过去几年的文献发表趋势
2025-12-09 11:42:23 | INFO | visualization_ai.workflow | 调用 LLM 进行需求分析...
2025-12-09 11:42:24 | INFO | visualization_ai.workflow | ✅ 分析结果 - 意图: trend
2025-12-09 11:42:24 | INFO | visualization_ai.workflow | ✅ 分析结果 - 实体: ['year']
```

### 🚀 后续建议

- [ ] 生产环境部署时调整日志级别（INFO）
- [ ] 添加日志文件大小限制和归档
- [ ] 考虑使用 Redis 替代内存缓存
- [ ] 添加 Prometheus 监控集成
- [ ] 性能瓶颈分析和优化

### 🎉 里程碑

- ✅ Day 1: 需求分析 Agent
- ✅ Day 2: 模板匹配 Agent
- ✅ Day 3: 数据处理 Agent
- ✅ Day 4: 图表生成 Agent
- ✅ Day 5: LangGraph 工作流集成
- ✅ **Day 6: 调试与优化**
- ✅ **生产就绪的监控和日志系统**

---

## Day 5 (2025-12-09) - LangGraph 工作流集成 ✅

### 🎯 核心目标
使用 LangGraph 串联 4 个 Agent，并集成到 FastAPI 中

### ✅ 完成内容

#### 1. LangGraph 工作流实现
- **文件**: `backend/app/workflows/chart_workflow.py`
- **核心功能**:
  - 定义 `WorkflowState` 状态类型
  - 实现 4 个节点函数（需求分析、模板匹配、数据处理、图表生成）
  - 构建状态图（StateGraph）
  - 自动化状态流转和错误处理

#### 2. FastAPI 集成
- **文件**: 
  - `backend/app/services/chart_service_v2.py` - LangGraph 服务层
  - `backend/app/api/chart.py` - 新增 V2 API 端点
- **API 端点**:
  - `POST /api/chart/v2/generate_chart` - 使用 LangGraph 生成图表
  - `GET /api/chart/v2/templates` - 获取模板信息
  - `GET /api/chart/v2/data_sources` - 获取数据源列表

#### 3. 测试套件
- **文件**: 
  - `backend/test_langgraph_workflow.py` - 工作流测试
  - `backend/test_api_v2.py` - API 集成测试
- **测试结果**: ✅ 全部通过（2/2 测试用例）

### 📊 工作流架构

```
用户查询 → LangGraph 工作流
              ↓
    ┌─────────────────────┐
    │  需求分析 Agent     │
    └─────────┬───────────┘
              ↓
    ┌─────────────────────┐
    │  模板匹配 Agent     │
    └─────────┬───────────┘
              ↓
    ┌─────────────────────┐
    │  数据处理 Agent     │
    └─────────┬───────────┘
              ↓
    ┌─────────────────────┐
    │  图表生成 Agent     │
    └─────────┬───────────┘
              ↓
         Vega-Lite 规范
```

### 🔧 技术亮点

1. **状态管理**
   - 使用 TypedDict 定义工作流状态
   - 在 Agent 间自动传递和更新状态
   - 完整的错误追踪机制

2. **优雅降级**
   - 某步骤失败时跳过后续步骤
   - 保留失败前的所有结果
   - 详细的错误信息记录

3. **服务层封装**
   - 将 LangGraph 工作流封装为服务
   - 统一的响应格式
   - 兼容现有 API 结构

4. **版本管理**
   - 保留 V1 (MVP 版本)
   - 新增 V2 (LangGraph 版本)
   - 无缝切换和对比

### 🎨 API 使用示例

```python
# 调用 V2 API
import httpx

async with httpx.AsyncClient() as client:
    response = await client.post(
        "http://localhost:8000/api/chart/v2/generate_chart",
        json={
            "query": "展示过去几年的文献发表趋势",
            "data_source": "literature.json"
        }
    )
    result = response.json()
```

### 📝 关键文件列表

```
backend/
├── app/
│   ├── workflows/
│   │   ├── __init__.py
│   │   └── chart_workflow.py              # LangGraph 工作流
│   ├── services/
│   │   ├── chart_service.py               # V1 服务（MVP）
│   │   └── chart_service_v2.py            # V2 服务（LangGraph）
│   └── api/
│       └── chart.py                       # API 路由（V1 + V2）
├── test_langgraph_workflow.py             # 工作流测试
└── test_api_v2.py                         # API 测试
```

### 🎉 里程碑

- ✅ Day 1: 需求分析 Agent
- ✅ Day 2: 模板匹配 Agent  
- ✅ Day 3: 数据处理 Agent
- ✅ Day 4: 图表生成 Agent
- ✅ **Day 5: LangGraph 工作流集成**
- ✅ **完整的 API 服务可用**

### 📈 测试结果

**工作流测试**:
- ✅ 测试用例 1: "展示过去几年的文献发表趋势" - 成功
  - 意图: trend
  - 图表: line (置信度 0.95)
  - 数据: 25 行
  - 方法: LLM 生成

- ✅ 测试用例 2: "比较不同年份的文献数量" - 成功
  - 意图: comparison
  - 图表: bar (置信度 0.95)
  - 数据: 25 行
  - 方法: LLM 生成

### 🔍 下一步

- [ ] 前端对接 V2 API
- [ ] 添加缓存机制
- [ ] 性能优化和并行处理
- [ ] 监控和日志系统

---

## Day 4 (2025-12-08) - 图表生成 Agent 开发完成 ✅

### 🎯 核心目标
实现图表生成 Agent，完成从需求到可视化的完整 4 个 Agent 工作流

### ✅ 完成内容

#### 1. 图表生成 Agent 实现
- **文件**: `backend/app/agents/chart_generation_agent.py`
- **核心功能**:
  - 三种生成模式: LLM、规则、兜底
  - 智能模板适配和字段映射
  - 数据注入和 Vega-Lite 规范生成
  - 完善的降级机制

#### 2. Prompt 设计
- **文件**: `backend/app/agents/prompts/chart_generation_prompt.py`
- **特点**: 中文 Prompt，包含详细的任务说明和输出格式要求

#### 3. 测试套件
- **单元测试**: 
  - `backend/app/agents/test_chart_generation.py` - 基础功能测试
  - `backend/test_chart_generation_only.py` - 完整测试套件（5个测试用例）
- **集成测试**: 
  - `backend/test_e2e_agents.py` - 完整 4 个 Agent 端到端测试
  - `backend/test_e2e_quick.py` - 快速验证版本
- **测试结果**: ✅ 全部通过

#### 4. 模板库统一
- **问题修复**: 统一使用 `unified_templates.json`
- **解决方案**: 
  - ChartGenerationAgent 从 `vegalite_templates.json` 切换到 `unified_templates.json`
  - 确保模板 ID 在所有 Agent 间一致
  - 修复了模板代码字段名（`code` vs `code_template`）

#### 5. 端到端测试验证
**测试流程**:
```
需求分析 → 模板匹配 → 数据处理 → 图表生成
```

**测试结果**:
- ✅ Step 1: 需求分析 - 意图识别成功（intent: trend）
- ✅ Step 2: 模板匹配 - LLM 重排序，置信度 0.95
- ✅ Step 3: 数据处理 - 生成并执行数据转换代码
- ✅ Step 4: 图表生成 - LLM 生成 Vega-Lite 规范
- ✅ Vega-Lite 验证 - Schema、Data、Mark 全部通过

### 📊 技术亮点

1. **三层降级机制**
   - 优先使用 LLM 智能生成
   - 降级到规则模式（基于字段映射）
   - 最终兜底模式（基本柱状图）

2. **智能字段映射**
   - LLM 自动推断字段对应关系
   - 支持复杂的数据类型转换
   - 处理多层 Vega-Lite 结构（layer）

3. **完善的错误处理**
   - 模板不存在时的容错
   - 数据格式异常的处理
   - LLM 调用失败的降级

### 🔧 技术栈
- **LLM**: DeepSeek-V3 (SiliconFlow API)
- **可视化**: Vega-Lite v5
- **模板库**: unified_templates.json (200个模板)

### 📝 关键文件列表
```
backend/
├── app/
│   ├── agents/
│   │   ├── chart_generation_agent.py          # 图表生成 Agent
│   │   ├── prompts/
│   │   │   └── chart_generation_prompt.py     # 中文 Prompt
│   │   └── test_chart_generation.py           # 基础测试
│   └── data/
│       └── templates/
│           └── unified_templates.json          # 统一模板库
├── test_chart_generation_only.py              # 完整单元测试
├── test_e2e_agents.py                          # 端到端测试
└── test_e2e_quick.py                           # 快速验证测试
```

### 🎉 里程碑
- ✅ Day 1: 需求分析 Agent
- ✅ Day 2: 模板匹配 Agent  
- ✅ Day 3: 数据处理 Agent
- ✅ **Day 4: 图表生成 Agent**
- ✅ **完整 4 个 Agent 工作流验证通过**

### 🐛 已修复问题
1. 模板 ID 不匹配导致降级到 fallback
2. Vega-Lite layer 结构的验证逻辑
3. 模板代码字段名不一致
4. `_extract_chart_type` 方法位置错误

### 📈 测试覆盖
- ✅ LLM 生成模式
- ✅ 规则生成模式
- ✅ 兜底模式
- ✅ 复杂多维度数据
- ✅ 错误处理
- ✅ 端到端集成

---

## Day 3 (2025-12-07) - 数据处理 Agent 开发完成 ✅

### 🎯 核心目标
实现数据处理 Agent，支持 LLM 生成代码和沙箱执行

### ✅ 完成内容
- 数据处理 Agent 实现
- 代码沙箱执行环境
- Prompt 设计和优化
- 测试用例编写

---

## Day 2 (2025-12-06) - 模板匹配 Agent 开发完成 ✅

### 🎯 核心目标
实现模板匹配 Agent，支持向量检索、规则过滤和 LLM 重排序

### ✅ 完成内容
- 向量存储构建（ChromaDB）
- 模板匹配 Agent 实现
- 三阶段匹配策略
- 测试用例编写

---

## Day 1 (2025-12-05) - 需求分析 Agent 开发完成 ✅

### 🎯 核心目标
实现需求分析 Agent，理解用户意图

### ✅ 完成内容
- 需求分析 Agent 实现
- 意图识别、实体提取、约束理解
- Prompt 设计
- 测试用例编写

---

## 项目初始化 (2025-12-04)

### ✅ 完成内容
- 项目结构搭建
- 环境配置
- 依赖安装
- 模板库准备
