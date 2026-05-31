# AutoNovel — 多 Agent 协作自动写小说系统

## 🎯 架构

```
用户输入设定
    ↓
① Director Agent（总导演）→ 生成大纲
    ↓
② Worldbuilder Agent（世界观）→ 世界规则
    ↓
③ Character Designer Agent（角色）→ 角色表
    ↓
④ Plot Master Agent（剧情）→ 分章规划
    ↓
⑤ Writer Agent（写手）→ 逐章扩写
    ↓
⑥ Editor Agent（编辑）→ 审阅润色
    ↓
⑦ Summarizer Agent（摘要）→ 上下文记忆
    ↓
循环 ⑤→⑥→⑦ 直到写完所有章节
```

每个 Agent 可以配置不同的 LLM API，充分利用多 API 资源。

## 🚀 快速开始

```bash
# 1. 配置环境变量
cp .env.example .env
# 编辑 .env 填写你的 API Key

# 2. 启动
docker compose up -d

# 3. 访问
# 前端: http://localhost:3010
# API:  http://localhost:8000/docs
```

## 📡 API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/novels | 小说列表 |
| POST | /api/novels | 创建小说 |
| GET | /api/novels/:id | 小说详情 |
| DELETE | /api/novels/:id | 删除小说 |
| GET | /api/novels/:id/chapters | 章节列表 |
| GET | /api/novels/:id/chapters/:num | 章节内容 |
| PUT | /api/novels/:id/chapters/:num | 编辑章节 |
| GET | /api/novels/:id/characters | 角色列表 |
| GET | /api/novels/:id/logs | Agent 日志 |
| POST | /api/pipeline/plan/:id | 启动规划阶段 |
| POST | /api/pipeline/generate/:id | 全流程生成 |
| POST | /api/pipeline/generate-chapter/:id/:num | 生成单章 |
| GET | /api/pipeline/progress/:id | 流水线进度 |

## 🤖 Agent 配置

每个 Agent 支持独立配置 API：

```env
# 强模型做大纲
DIRECTOR_API_BASE=https://integrate.api.nvidia.com/v1
DIRECTOR_MODEL=deepseek-ai/deepseek-r1

# 写作模型
WRITER_API_BASE=https://api.anthropic.com/v1
WRITER_MODEL=claude-sonnet-4-20250514

# 小模型做摘要
SUMMARIZER_API_BASE=https://api.openai.com/v1
SUMMARIZER_MODEL=gpt-4o-mini
```

## 📁 项目结构

```
autonovel/
├── backend/              # FastAPI 后端
│   ├── agents/           # 7 个 Agent 实现
│   │   ├── base.py       # Agent 基类
│   │   ├── director.py   # 总导演
│   │   ├── worldbuilder.py
│   │   ├── character_designer.py
│   │   ├── plot_master.py
│   │   ├── writer.py     # 写手
│   │   ├── editor.py     # 编辑
│   │   ├── summarizer.py
│   │   └── orchestrator.py  # 流水线调度
│   ├── api/              # API 路由
│   ├── main.py           # FastAPI 入口
│   ├── models.py         # 数据模型
│   ├── schemas.py        # Pydantic 模型
│   ├── config.py         # 配置管理
│   └── database.py       # 数据库
├── frontend/             # Next.js 前端
│   └── app/
│       ├── page.tsx      # 仪表盘
│       ├── novel/new/    # 新建小说
│       ├── novel/[id]/   # 小说详情
│       └── settings/     # Agent 配置
├── docker-compose.yml
└── .env.example
```
