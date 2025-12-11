# 交互式工作流使用指南

## 概述

交互式工作流模式允许用户分步骤生成可视化图表，每个步骤都可以查看中间结果并进行修改。

## 功能特性

### 1. 数据源管理
- **数据上传**：支持上传 JSON 和 CSV 格式的数据文件
- **数据集选择**：可以选择系统内置的数据集
- **优先级**：上传的数据优先于选择的数据集使用

### 2. 分步骤执行

工作流包含 4 个主要步骤：

#### 步骤 1: 需求分析
- **功能**：分析用户查询的意图和实体
- **输出**：
  - 用户意图（如：趋势分析、分布比较等）
  - 实体列表（如：年份、文献数量等）
  - 推荐的图表类型
- **可编辑**：是

#### 步骤 2: 模板匹配
- **功能**：匹配最合适的图表模板
- **输出**：
  - 图表类型（如：line, bar, scatter等）
  - 模板名称
  - 匹配置信度
  - 匹配原因
- **可编辑**：是

#### 步骤 3: 数据处理
- **功能**：加载和处理数据
- **输出**：
  - 数据行数和字段数
  - 字段列表
  - 样例数据
  - 处理代码
- **可编辑**：是

#### 步骤 4: 图表生成
- **功能**：生成最终的可视化图表
- **输出**：
  - 生成方法（rule-based/LLM-based）
  - 图表规约（Vega-Lite Spec）
  - 生成说明
- **可编辑**：否（最终结果）

### 3. 结果编辑

在每个可编辑步骤中：
- 点击"编辑结果"按钮进入编辑模式
- 修改 JSON 格式的输出
- 点击"保存修改"后，修改会被应用到后续步骤

### 4. 导航功能

- **上一步**：返回到上一个步骤查看或修改
- **下一步**：执行下一个步骤
- **返回配置**：从结果页返回配置页面
- **重新开始**：清空所有数据重新开始

## 使用流程

### 前端访问
1. 启动前端服务：`cd frontend && npm run dev`
2. 访问交互式模式：`http://localhost:5000/interactive`

### 操作步骤

1. **配置任务**
   ```
   - 输入查询问题（必填）
   - 上传数据文件（可选）或选择数据集（可选）
   - 点击"开始生成流程"
   ```

2. **逐步执行**
   ```
   - 系统自动执行当前步骤
   - 查看步骤输出结果
   - 如需修改，点击"编辑结果"
   - 点击"下一步"继续
   ```

3. **查看结果**
   ```
   - 所有步骤完成后查看最终图表
   - 可以返回配置重新生成
   - 可以查看处理步骤回顾
   ```

## API 接口

### 后端接口

基础 URL: `http://localhost:8888/api/interactive`

#### 1. 需求分析
```
POST /step/analysis
Body: {
  "query": "用户查询",
  "data_source": "数据源文件名",
  "uploaded_data": [...] // 可选
}
```

#### 2. 模板匹配
```
POST /step/template_matching
Body: {
  "query": "用户查询",
  "data_source": "数据源文件名",
  "previous_output": {...}, // 上一步的输出
  "uploaded_data": [...] // 可选
}
```

#### 3. 数据处理
```
POST /step/data_processing
Body: {
  "query": "用户查询",
  "data_source": "数据源文件名",
  "previous_output": {...}, // 上一步的输出
  "uploaded_data": [...] // 可选
}
```

#### 4. 图表生成
```
POST /step/chart_generation
Body: {
  "query": "用户查询",
  "data_source": "数据源文件名",
  "previous_output": {...}, // 上一步的输出
  "uploaded_data": [...] // 可选
}
```

#### 5. 数据上传
```
POST /upload_data
Content-Type: multipart/form-data
Body: file (JSON/CSV)
```

## 测试

运行测试脚本验证交互式 API：

```bash
cd backend
python test_interactive_api.py
```

测试将执行完整的 4 步工作流，并将结果保存到 `test_interactive_output.json`。

## 示例

### 查询示例
- "展示近几年文献的年份分布趋势"
- "比较各类别的文献数量"
- "显示作者发表文献的数量分布"

### 数据格式示例

**JSON 格式**：
```json
[
  {
    "year": 2020,
    "category": "AI",
    "count": 45
  },
  {
    "year": 2021,
    "category": "AI",
    "count": 52
  }
]
```

**CSV 格式**：
```csv
year,category,count
2020,AI,45
2021,AI,52
```

## 注意事项

1. **数据优先级**：如果同时上传了数据和选择了数据集，将优先使用上传的数据
2. **编辑格式**：编辑结果时必须保持 JSON 格式正确，否则无法保存
3. **步骤依赖**：每个步骤的输出会作为下一步的输入，修改会影响后续步骤
4. **错误处理**：如果某个步骤失败，可以返回上一步重新执行

## 技术栈

- **前端**：React + TypeScript + Vite + Tailwind CSS
- **后端**：FastAPI + Python
- **可视化**：Vega-Lite
- **AI**：DeepSeek-V3 (通过 OpenAI API)

## 文件结构

```
frontend/client/src/
├── components/
│   ├── DataUpload.tsx          # 数据上传组件
│   ├── DatasetSelector.tsx     # 数据集选择组件
│   └── StepPage.tsx            # 步骤页面组件
├── pages/
│   └── Interactive.tsx         # 交互式主页面

backend/app/
├── api/
│   └── chart_interactive.py    # 交互式API路由
└── test_interactive_api.py     # API测试脚本
```

## 后续优化

- [ ] 添加步骤之间的数据缓存
- [ ] 支持保存和加载工作流
- [ ] 添加更多可视化的步骤输出
- [ ] 支持批量处理多个查询
- [ ] 添加步骤执行历史记录
