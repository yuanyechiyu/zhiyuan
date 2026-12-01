# 知源 · RAG 知识库问答系统

基于检索增强生成（RAG）的知识库问答平台：上传文档构建知识库，经过查询改写、向量检索、重排后由大模型流式生成回答。

## 功能特性

- **用户认证**：注册 / 登录（阿里云短信验证码），JWT 鉴权
- **知识库管理**：创建、查询、删除知识库
- **文档管理**：上传 PDF / DOCX，自动解析、分块、向量化入库
- **智能问答**：查询改写 → 向量检索 → Rerank 重排 → LLM 流式回答（SSE）
- **对话记录**：会话与消息持久化，自动生成会话标题

## 技术栈

| 端 | 技术 |
|----|------|
| 前端 | Vue 3 + TypeScript + Vite + Element Plus + Pinia + Tailwind CSS |
| 后端 | FastAPI + LangChain + SQLAlchemy |
| 数据 | PostgreSQL（pgvector 向量存储）· Redis · MinIO 对象存储 |
| 模型 | DeepSeek（对话生成）· BGE-M3（向量化）· BGE-Reranker-v2-M3（重排） |

## 项目结构

```
zhiyuan/
├── backend/                # FastAPI 后端
│   └── app/
│       ├── api/v1/         # 路由：auth / knowledge / documents / chat
│       ├── core/           # 配置、依赖注入、安全（JWT）
│       ├── db/             # 数据库会话与建表
│       ├── infra/          # 阿里云短信、MinIO、Redis 客户端
│       ├── models/         # SQLAlchemy ORM 模型
│       ├── rag/            # RAG 核心：解析 / 分块 / 向量 / 检索 / 重排 / 生成
│       ├── schemas/        # Pydantic 请求与响应模型
│       └── services/       # 业务逻辑
└── frontend/               # Vue 3 前端
    └── src/
```

## 快速开始

### 1. 启动后端

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env          # 填入真实配置
uvicorn app.main:app --reload --port 8000
```

### 2. 启动前端

```bash
cd frontend
npm install
npm run dev
```

### 依赖服务

| 服务 | 用途 |
|------|------|
| PostgreSQL | 业务数据 + pgvector 向量存储 |
| Redis | 缓存 / 验证码 |
| MinIO | 文档对象存储 |
| DeepSeek / SiliconFlow API Key | 对话、向量化、重排模型 |
| 阿里云短信服务 | 注册登录验证码 |

## 环境变量

复制 `backend/.env.example` 为 `backend/.env`，填写模型 API Key、数据库 / Redis / MinIO 连接信息、阿里云短信密钥及 JWT 密钥。`.env` 已被 `.gitignore` 排除，不会进入版本库。

## API 文档

后端启动后访问 Swagger UI：http://localhost:8000/docs

健康检查：http://localhost:8000/health