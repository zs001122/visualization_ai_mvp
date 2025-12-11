# 数据可视化 AI 系统 - 后端服务

## 概述

这是一个基于大语言模型（LLM）驱动的数据可视化智能系统的后端服务。系统通过四个核心 Agent 串联协作，实现从用户自然语言查询到可视化图表生成的完整工作流。

## 系统架构

```
用户查询 
    ↓
需求分析 Agent (Requirement Analysis)
    ↓
模板匹配 Agent (Template Matching)
    ↓
数据处理 Agent (Data Processing)
    ↓
图表生成 Agent (Chart Generation)
    ↓
可视化结果
```

## 技术栈

- **框架**: FastAPI + Uvicorn
- **LLM**: SiliconFlow DeepSeek-V3
- **向量检索**: ChromaDB + LangChain
- **数据处理**: Pandas
- **编排**: LangGraph

## 环境配置

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件（或设置系统环境变量）：

```bash
# SiliconFlow API 配置
SILICONFLOW_API_KEY=sk-mshidhzwkdylnecunlooahsmvxyzazhvybjjbbqkhlwgnabb
SILICONFLOW_API_BASE=https://api.siliconflow.cn/v1

# 可选：向量存储路径
CHROMA_DB_PATH=./chroma_db
```

## 项目结构

```
backend/
├── app/
│   ├── agents/              # Agent 模块
│   │   ├── analysis_agent.py          # 需求分析 Agent
│   │   ├── prompts/
│   │   │   └── analysis_prompt.py     # Prompt 模板
│   │   └── test_analysis_agent.py     # 测试
│   ├── api/                 # API 路由
│   │   └── chart.py                   # 图表生成端点
│   ├── models/              # 数据模型
│   │   ├── agent_models.py            # Agent 输出模型
│   │   ├── request.py                 # 请求模型
│   │   └── response.py                # 响应模型
│   ├── services/            # 业务服务
│   │   └── chart_service.py           # 图表服务
│   ├── utils/               # 工具模块
│   │   ├── data_loader.py             # 数据加载器
│   │   ├── vector_store.py            # 向量存储
│   │   ├── template_builder.py        # 模板构建器
│   │   └── test_vector_store.py       # 测试
│   ├── data/                # 数据文件
│   │   └── templates/                 # 图表模板库
│   │       ├── d3_templates.json
│   │       ├── vegalite_templates.json
│   │       └── unified_templates.json
│   └── main.py              # 应用入口
└── requirements.txt         # 依赖列表
```

## 快速开始

### 1. 启动后端服务

```bash
cd backend
python app/main.py
```

服务默认运行在 `http://localhost:8000`

### 2. API 端点

#### 生成图表
```
POST /api/chart/generate
```

**请求示例:**
```json
{
    "query": "请显示过去5年的销售趋势",
    "data_source": "literature.json",
    "chart_type": "line"
}
```

**响应示例:**
```json
{
    "status": "success",
    "chart_spec": {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "data": {...},
        "mark": "line",
        "encoding": {...}
    },
    "steps": [
        {"stage": "analysis", "result": {...}},
        {"stage": "template_matching", "result": {...}},
        {"stage": "data_processing", "result": {...}},
        {"stage": "chart_generation", "result": {...}}
    ]
}
```

## 核心 Agent 详解

### 1. 需求分析 Agent (Requirement Analysis)

**功能**: 理解用户的自然语言查询，提取意图和关键实体。

**输入**: 用户查询 + 数据 Schema

**输出**: 
```json
{
    "intent": "trend",
    "entities": ["sales", "year"],
    "constraints": ["last 5 years"],
    "reasoning": "用户明确要求按时间段显示'趋势'。"
}
```

**支持的意图类型**:
- `trend` - 趋势分析
- `comparison` - 对比分析
- `distribution` - 分布分析
- `composition` - 组成分析
- `relationship` - 关系分析
- `spatial` - 空间分布
- `general` - 通用查询

### 2. 模板匹配 Agent (Template Matching)

**功能**: 基于分析结果推荐最合适的图表模板。

**输入**: 结构化意图 + 数据特征

**输出**: Top-3 推荐模板

**推荐策略**:
- 向量相似度检索
- 规则过滤（基于数据类型、字段数量等）
- LLM 重排序

### 3. 数据处理 Agent (Data Processing)

**功能**: 根据图表需求处理原始数据。

**输入**: 原始数据 + 目标图表的数据要求

**输出**: 处理后的数据（JSON 格式）

**支持的操作**:
- 聚合 (`groupby`, `sum`, `count`)
- 过滤 (`query`, `isin`)
- 排序 (`sort_values`)
- 基础变换 (`melt`, `pivot`)

### 4. 图表生成 Agent (Chart Generation)

**功能**: 生成最终的 Vega-Lite 图表配置。

**输入**: 处理后的数据 + 选定模板 + 用户要求

**输出**: 完整的 Vega-Lite JSON

## Prompt 管理

所有 Prompt 模板位于 `app/agents/prompts/` 目录。采用中文编写，便于理解和调整。

### 快速修改 Prompt

1. 编辑对应的 `.py` 文件
2. 修改 `*_SYSTEM_PROMPT` 或 `*_USER_PROMPT` 字符串
3. 重启服务即可生效

## 模板库

### 统一模板 Schema

每个模板包含以下字段：

```json
{
    "id": "vegalite_line_001",
    "name": "折线图",
    "chart_type": "line",
    "library": "vega-lite",
    "task_type": "trend",
    "description": "用于展示随时间变化的趋势",
    "match_keywords": ["趋势", "时间序列", "变化"],
    "code_template": {...},
    "data_schema": {...}
}
```

### 添加新模板

1. 编辑 `app/data/templates/unified_templates.json`
2. 添加新的模板对象
3. 运行 `python app/utils/test_vector_store.py` 重建索引

## 测试

### 运行单元测试

```bash
# 测试需求分析 Agent
python app/agents/test_analysis_agent.py

# 测试向量存储
python app/utils/test_vector_store.py
```

## 常见问题

### 1. API Key 配置错误

**错误信息**: `SILICONFLOW_API_KEY not found`

**解决方案**:
- 检查 `.env` 文件或环境变量是否正确设置
- 确保 API Key 有效且未过期

### 2. JSON 生成格式错误

**错误信息**: `Parsing error: JSON decode error`

**解决方案**:
- 检查 Prompt 是否正确配置
- 尝试调整 `temperature` 参数
- 增加 Prompt 中的 Few-Shot 示例

### 3. 向量索引加载失败

**错误信息**: `Vector store not initialized`

**解决方案**:
- 确保 `CHROMA_DB_PATH` 目录存在
- 运行 `python app/utils/test_vector_store.py` 重建索引

## 性能优化建议

1. **缓存**: 在前端缓存已生成的图表配置
2. **批处理**: 支持多个查询的批量处理
3. **模型选择**: 根据查询复杂度选择合适的模型
4. **数据过滤**: 在数据加载时进行预过滤，减少处理时间

## 路线图

- [ ] Day 2: 模板匹配 Agent 完成
- [ ] Day 3: 数据处理 Agent 完成
- [ ] Day 4: 图表生成 Agent 完成
- [ ] Day 5: LangGraph 工作流串联
- [ ] Day 6-7: 调试、优化和文档完善

## 许可证

MIT

## 联系方式

如有问题或建议，请联系开发团队。
