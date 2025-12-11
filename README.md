# 智能可视化图表生成系统

基于大模型（DeepSeek-V3）的智能数据可视化图表生成系统，支持自然语言输入，自动生成 Vega-Lite 图表。

## 🎯 核心功能

- **自然语言转图表**：输入中文描述，自动生成可视化图表
- **智能 Agent 流程**：需求分析 → 模板匹配 → 数据处理 → 图表生成
- **多种交互模式**：
  - 快速模式：一键生成图表
  - 交互式模式：分步骤可视化、可编辑中间结果
- **数据灵活性**：支持上传 CSV/JSON 或使用内置数据集

## 🏗️ 技术栈

### 后端
- **框架**：FastAPI
- **AI模型**：DeepSeek-V3（通过 SiliconFlow API）
- **向量数据库**：ChromaDB
- **数据处理**：Pandas + Text2SQL
- **工作流编排**：LangGraph

### 前端
- **框架**：React + TypeScript
- **构建工具**：Vite
- **样式**：Tailwind CSS + shadcn/ui
- **可视化**：Vega-Lite

## 📦 环境要求

- Python 3.10+
- Node.js 16+ (推荐 v18)
- pnpm (推荐) 或 npm

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd visualization_ai_mvp
```

### 2. 后端设置

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入 SILICONFLOW_API_KEY

# 启动后端服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001
```

后端服务将运行在：`http://localhost:8001`

### 3. 前端设置

```bash
cd frontend

# 安装依赖
pnpm install  # 或 npm install

# 启动开发服务器
pnpm run dev  # 或 npm run dev
```

前端服务将运行在：`http://localhost:5173`

## 📖 使用指南

### 快速模式

1. 访问 `http://localhost:5173`
2. 在输入框输入查询，例如："展示近几年文献的年份分布趋势"
3. 点击发送，系统自动生成图表

### 交互式模式

1. 访问 `http://localhost:5173/interactive`
2. （可选）上传数据文件（CSV/JSON）
3. 输入查询问题
4. 系统自动执行四个步骤：
   - 需求分析：理解用户意图
   - 模板匹配：选择最佳图表类型
   - 数据处理：加载和处理数据
   - 图表生成：渲染最终图表
5. 每个步骤结果可在右侧面板查看

## 🎨 示例查询

- "展示近几年文献的年份分布趋势"
- "比较各类别的文献数量"
- "显示作者发表文献的数量分布"
- "展示引用数和年份的关系"

## 📁 项目结构

```
visualization_ai_mvp/
├── backend/                 # 后端服务
│   ├── app/
│   │   ├── agents/         # Agent 模块
│   │   ├── api/            # API 路由
│   │   ├── models/         # 数据模型
│   │   ├── services/       # 业务服务
│   │   ├── utils/          # 工具函数
│   │   └── workflows/      # LangGraph 工作流
│   ├── datasets/           # 数据集
│   └── requirements.txt    # Python 依赖
│
├── frontend/               # 前端应用
│   └── client/
│       ├── src/
│       │   ├── components/ # React 组件
│       │   ├── pages/      # 页面
│       │   └── lib/        # 工具函数
│       └── package.json    # Node.js 依赖
│
└── README.md              # 项目文档
```

## 🔧 配置说明

### 环境变量 (.env)

```env
# SiliconFlow API 配置
SILICONFLOW_API_KEY=your_api_key_here
SILICONFLOW_API_BASE=https://api.siliconflow.cn/v1

# 向量数据库配置
CHROMA_PERSIST_DIRECTORY=./chroma_db
```

### 端口配置

- 后端 API：8001
- 前端服务：5173

## 🐛 常见问题

### 1. 后端启动失败

- 检查 Python 版本是否 >= 3.10
- 确保已安装所有依赖
- 检查 `.env` 文件是否配置正确

### 2. 前端无法连接后端

- 确认后端服务运行在 8001 端口
- 检查防火墙设置
- 查看浏览器控制台的网络请求

### 3. 向量检索失败

- 首次运行需要构建向量索引
- 运行：`python backend/rebuild_vector_store.py`

## 📄 许可证

MIT License

## 👥 贡献

欢迎提交 Issue 和 Pull Request！

## 📮 联系方式

如有问题，请通过 GitHub Issues 联系。
