# 交互式图表生成模式 - Day 7 Feature

## 🎯 功能概述

交互式模式允许用户在每个 Agent 执行阶段进行**确认、修改和重试**，提供更精细的控制和更好的用户体验。

## 📊 两种模式对比

### 模式 1: 一键生成（原有模式）
- **路径**: `/` (主页)
- **特点**: 
  - 一次性执行完整工作流
  - 自动化程度高，速度快
  - 适合快速生成图表
  - 使用 V2 API: `/api/chart/v2/generate_chart`

### 模式 2: 交互式生成（新功能）✨
- **路径**: `/interactive`
- **特点**:
  - 分步执行，每步可确认/修改
  - 用户控制力强，灵活性高
  - 适合精细化图表生成
  - 使用独立 API: `/api/interactive/step{1-4}/*`

## 🔄 交互式工作流

```
┌─────────────────────────────────────┐
│  用户输入查询                         │
└──────────────┬──────────────────────┘
               ↓
┌──────────────────────────────────────┐
│  Step 1: 需求分析                     │
│  - 识别意图 (trend/comparison/...)   │
│  - 提取实体 (year, category...)      │
│  [✓ 确认] [⟳ 重新分析]               │
└──────────────┬───────────────────────┘
               ↓
┌──────────────────────────────────────┐
│  Step 2: 模板匹配                     │
│  - 展示推荐的 3 个模板                │
│  - 显示置信度评分                     │
│  [选择模板] → 用户手动选择             │
└──────────────┬───────────────────────┘
               ↓
┌──────────────────────────────────────┐
│  Step 3: 数据处理                     │
│  - 显示处理后的数据行数               │
│  - 展示生成的 Pandas 代码             │
│  [✓ 确认并生成图表]                  │
└──────────────┬───────────────────────┘
               ↓
┌──────────────────────────────────────┐
│  Step 4: 图表生成                     │
│  - 显示生成方法                       │
│  - 渲染最终图表                       │
│  [查看图表]                          │
└──────────────────────────────────────┘
```

## 🛠️ 后端 API 设计

### 交互式 API 端点

#### 1. Step 1: 需求分析
```http
POST /api/interactive/step1/analyze
Content-Type: application/json

{
  "query": "展示过去几年的文献发表趋势",
  "data_source": "literature.json"
}
```

**响应**:
```json
{
  "success": true,
  "result": {
    "intent": "trend",
    "entities": ["year", "publication"],
    "constraints": ["过去几年"],
    "data_schema": { ... }
  }
}
```

#### 2. Step 2: 模板匹配
```http
POST /api/interactive/step2/match
Content-Type: application/json

{
  "analysis_result": { ... },
  "data_schema": { ... }
}
```

**响应**:
```json
{
  "success": true,
  "recommendations": [
    {
      "template_id": "line_chart_01",
      "template_name": "Simple Line Chart",
      "chart_type": "line",
      "confidence_score": 0.95
    },
    ...
  ]
}
```

#### 3. Step 3: 数据处理
```http
POST /api/interactive/step3/process
Content-Type: application/json

{
  "query": "...",
  "data_source": "literature.json",
  "template_info": {
    "template_id": "line_chart_01",
    "chart_type": "line"
  }
}
```

#### 4. Step 4: 图表生成
```http
POST /api/interactive/step4/generate
Content-Type: application/json

{
  "template_id": "line_chart_01",
  "processed_data": [ ... ],
  "chart_requirements": { ... }
}
```

### 辅助 API

```http
# 获取所有模板列表
GET /api/interactive/templates/list

# 预览模板示例
POST /api/interactive/templates/preview?template_id=xxx
```

## 📁 文件结构

```
backend/
├── app/
│   ├── api/
│   │   ├── chart.py                    # V1/V2 一键生成 API
│   │   └── chart_interactive.py        # ✨ 交互式 API (新增)
│   └── main.py                         # 注册交互式路由

frontend/client/src/
├── pages/
│   ├── Home.tsx                        # 一键生成模式
│   └── Interactive.tsx                 # ✨ 交互式模式 (新增)
└── App.tsx                             # 添加 /interactive 路由
```

## 🎨 前端界面特性

### 步骤卡片设计
- **状态指示**: 待执行、处理中、已完成、失败
- **颜色区分**: 灰色(pending) → 蓝色(processing) → 绿色(completed) → 红色(failed)
- **交互按钮**:
  - ✓ 确认并继续
  - ⟳ 重新执行
  - ✎ 编辑结果（可选）

### 每步展示内容

**Step 1 - 需求分析**:
- 识别的意图
- 提取的实体
- [确认并继续] [重新分析]

**Step 2 - 模板匹配**:
- 推荐的 3 个模板卡片
- 每个卡片显示: 名称、类型、置信度
- [选择] 按钮 → 用户手动选择

**Step 3 - 数据处理**:
- 处理后的数据行数
- 生成的 Pandas 代码（可折叠）
- [确认并生成图表]

**Step 4 - 图表生成**:
- 生成方法 (LLM/规则/兜底)
- 最终图表预览
- [重新生成] [导出]（可选）

## 🚀 使用场景

### 场景 1: 快速生成
→ 使用**一键模式** (`/`)
- 测试 Demo
- 快速原型
- 自动化场景

### 场景 2: 精细控制
→ 使用**交互式模式** (`/interactive`)
- 生产环境
- 复杂需求
- 需要人工审核
- 对结果有明确预期

## 💡 未来扩展

### 可能的增强功能
1. **编辑功能**
   - 修改识别的意图
   - 手动调整实体
   - 编辑生成的代码

2. **历史记录**
   - 保存每个步骤的历史
   - 支持回退到任意步骤
   - 导出完整工作流

3. **模板预览**
   - 在选择前预览模板效果
   - 查看模板的示例图表

4. **批量操作**
   - 同时生成多个图表
   - 对比不同模板的效果

## 📝 测试建议

### 测试步骤
1. 启动后端: `uvicorn app.main:app --reload --port 8000`
2. 启动前端: `npm run dev`
3. 访问交互式模式: `http://localhost:5173/interactive`
4. 测试工作流:
   - 输入查询: "显示过去几年的文献发表趋势"
   - 确认需求分析结果
   - 选择推荐的折线图模板
   - 查看数据处理结果
   - 生成最终图表

### 关键测试点
- ✅ 每个步骤的状态转换
- ✅ 重试功能是否正常
- ✅ 错误处理和提示
- ✅ 数据在步骤间的正确传递
- ✅ 最终图表的正确渲染

## 🎉 优势总结

1. **用户控制力强**: 每步都可以人工介入
2. **透明度高**: 展示完整的推理过程
3. **灵活性好**: 支持重试和修改
4. **学习价值高**: 用户可以理解 AI 的决策过程
5. **调试友好**: 方便定位问题环节

---

**开发完成**: Day 7 ✅
**状态**: Ready for testing
**下一步**: 端到端测试 + 用户验收
