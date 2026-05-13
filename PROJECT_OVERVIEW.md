# DataMind - 智能数据分析平台 项目概览

> 最后更新：2026-05-10

---

## 一、项目简介

DataMind 是一个完整的智能数据分析平台，支持**传统拖拽分析**和 **AI 对话式分析**两种模式。平台提供从数据导入、分析处理、可视化展示到报告生成的全流程数据分析能力。

---

## 二、技术栈

| 层级 | 技术选型 | 版本 |
|------|----------|------|
| **后端框架** | FastAPI (Python) | 0.112.0 |
| **ASGI 服务器** | Uvicorn / Gunicorn | 0.29.0 / 21.2.0 |
| **ORM** | SQLAlchemy | 2.0.31 |
| **数据库** | SQLite（开发）/ PostgreSQL（生产） | - |
| **数据处理** | Pandas + NumPy | 2.2.3 / 1.26.4 |
| **认证** | JWT (python-jose + passlib/bcrypt) | HS256 |
| **数据验证** | Pydantic v2 | 2.8.2 |
| **前端（原型版）** | Vanilla HTML/CSS/JS + ECharts | - |
| **前端（正式版）** | Vue 3 + Vite + Element Plus + Pinia | 3.4+ / 5.2+ |
| **图表库** | ECharts | 5.4+ |
| **HTTP 客户端** | Fetch（原型）/ Axios（正式版） | - |
| **容器化** | Docker + Docker Compose | - |
| **Web 服务器** | Nginx（前端部署） | - |

---

## 三、项目目录结构

```
DAToolkit/
├── backend/                          # 后端服务
│   ├── app/
│   │   ├── main.py                   # FastAPI 应用入口
│   │   ├── config.py                 # 配置管理（环境变量）
│   │   ├── database.py               # 数据库连接与会话管理
│   │   ├── api/                      # API 路由层
│   │   │   ├── auth.py               # 认证接口
│   │   │   ├── projects.py           # 项目管理接口
│   │   │   ├── datasets.py           # 数据集接口
│   │   │   ├── analysis.py           # 分析任务接口
│   │   │   ├── chat.py               # AI 聊天接口
│   │   │   ├── reports.py            # 报告接口（待开发）
│   │   │   └── deps.py               # 公共依赖注入
│   │   ├── models/                   # SQLAlchemy 数据模型
│   │   │   ├── user.py               # 用户模型
│   │   │   ├── project.py            # 项目模型
│   │   │   ├── dataset.py            # 数据集模型
│   │   │   ├── analysis.py           # 分析任务模型
│   │   │   ├── chat.py               # 聊天对话/消息模型
│   │   │   └── report.py             # 报告模型
│   │   ├── schemas/                  # Pydantic 请求/响应模式
│   │   ├── services/                 # 业务逻辑层
│   │   │   ├── user_service.py
│   │   │   ├── project_service.py
│   │   │   ├── dataset_service.py
│   │   │   ├── analysis_service.py   # 核心分析引擎
│   │   │   ├── chat_service.py       # AI 对话引擎
│   │   │   └── report_service.py     # 报告生成服务
│   │   └── core/                     # 核心模块
│   │       ├── security.py           # JWT + 密码哈希
│   │       ├── dependencies.py       # 认证依赖注入
│   │       ├── exceptions.py         # 自定义异常体系
│   │       ├── logging.py            # 日志系统
│   │       ├── cache.py              # 缓存（待开发）
│   │       └── rate_limiter.py       # 速率限制（待开发）
│   ├── migrations/                   # 数据库迁移
│   ├── scripts/                      # 工具脚本
│   ├── requirements.txt              # Python 依赖
│   ├── Dockerfile                    # 后端 Docker 镜像
│   ├── docker-compose.yml            # 本地开发编排
│   └── .env.example                  # 环境变量模板
│
├── docs/
│   ├── frontend/                     # 前端原型版（Vanilla JS）
│   │   ├── index.html                # 单页面应用（所有视图）
│   │   ├── app.js                    # 应用主逻辑
│   │   ├── api.js                    # API 客户端封装
│   │   ├── auth.js                   # 认证模块
│   │   ├── enhanced_app.js           # 增强功能
│   │   ├── styles.css                # 样式表
│   │   ├── Dockerfile                # 前端 Docker 镜像
│   │   └── nginx.conf                # Nginx 配置
│   ├── screenshots/                  # 产品截图
│   └── *.md / *.py                   # 设计文档与分析脚本
│
├── frontend/                         # 前端正式版（Vue 3）
│   ├── src/
│   │   ├── views/                    # 页面组件
│   │   ├── components/               # 通用组件
│   │   ├── stores/                   # Pinia 状态管理
│   │   ├── api/                      # Axios API 封装
│   │   └── router/                   # Vue Router 路由
│   ├── jsconfig.json
│   └── node_modules/
│
├── .github/workflows/                # CI/CD（待配置）
├── docker-compose.prod.yml           # 生产环境编排（待配置）
├── deploy.sh                         # 部署脚本
├── QUICKSTART.md                     # 快速开始指南
└── README.md                         # 项目说明
```

---

## 四、系统架构

### 4.1 整体架构

```
┌─────────────────────────────────────────────────┐
│                   前端 (Vue 3 / Vanilla JS)       │
│   首页 | 数据导入 | 数据分析 | 可视化 | 报告 | AI助手 │
└──────────────────────┬──────────────────────────┘
                       │ HTTP (REST API)
                       ▼
┌─────────────────────────────────────────────────┐
│              Nginx (反向代理 + 静态资源)           │
│         /api/* → backend:8000                    │
│         /*    → 静态文件 (SPA)                    │
└──────────────────────┬──────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────┐
│              FastAPI 后端 (Python)                │
│  ┌─────────┐ ┌──────────┐ ┌─────────────────┐  │
│  │ API 路由 │→│ 业务服务  │→│ 数据访问 (ORM)  │  │
│  └─────────┘ └──────────┘ └────────┬────────┘  │
│  ┌─────────┐ ┌──────────┐         │            │
│  │ JWT认证  │ │ 异步任务  │         │            │
│  └─────────┘ └──────────┘         ▼            │
│                            ┌──────────┐         │
│                            │ SQLite/PG │         │
│                            └──────────┘         │
└─────────────────────────────────────────────────┘
```

### 4.2 后端分层架构

| 层级 | 目录 | 职责 |
|------|------|------|
| **路由层 (API)** | `app/api/` | 接收请求、参数校验、调用服务、返回响应 |
| **服务层 (Service)** | `app/services/` | 业务逻辑处理、数据分析引擎、AI 对话处理 |
| **数据层 (Model)** | `app/models/` | ORM 模型定义、数据库操作 |
| **模式层 (Schema)** | `app/schemas/` | Pydantic 请求/响应数据验证 |
| **核心层 (Core)** | `app/core/` | 安全认证、异常处理、日志、配置 |

---

## 五、功能模块

### 5.1 用户认证

| 功能 | 说明 |
|------|------|
| 用户注册 | 用户名 + 邮箱 + 密码，自动 bcrypt 哈希 |
| 用户登录 | 返回 Access Token（30分钟）+ Refresh Token（7天） |
| Token 刷新 | 使用 Refresh Token 获取新的 Access Token |
| 用户信息 | 获取当前登录用户详情 |

### 5.2 项目管理

| 功能 | 说明 |
|------|------|
| 项目 CRUD | 创建、查看、更新、删除项目 |
| 权限控制 | 仅项目所有者可修改/删除 |
| 分页查询 | 支持 skip/limit 分页 |

### 5.3 数据集管理

| 功能 | 说明 |
|------|------|
| 文件上传 | 支持 CSV / TSV / TXT / XLSX / XLS 格式 |
| 自动解析 | 上传后自动解析列名、类型、空值统计等元信息 |
| 数据预览 | 默认预览前 100 行数据 |
| 文件管理 | 删除数据集时同步删除物理文件 |

### 5.4 数据分析（核心功能）

支持 **6 种分析类型**，全部使用纯 Python + NumPy/Pandas 实现，无需第三方 ML 库：

| 分析类型 | 说明 | 实现方式 |
|----------|------|----------|
| **趋势分析** (trend) | 按分组列聚合，判断正/负趋势 | 均值/求和/计数聚合 |
| **对比分析** (comparison) | 按类别分组对比差异 | 最大/最小/平均值计算 |
| **分布分析** (distribution) | 数值分布统计 | 直方图（10分箱）+ 均值/中位数/标准差 |
| **相关性分析** (correlation) | 变量间相关系数 | 相关系数矩阵，筛选强相关（>0.5）变量对 |
| **回归分析** (regression) | 线性回归拟合 | 手写最小二乘法，计算斜率/截距/R² |
| **聚类分析** (clustering) | K-Means 聚类 | 手写 K-Means 算法，返回标签和惯性值 |
| **描述统计** (descriptive_stats) | 基本统计量 | 所有数值列的 count/mean/std/min/max |

分析任务通过 FastAPI `BackgroundTasks` 异步执行，状态流转：`pending → running → completed/failed`

### 5.5 AI 对话助手

| 功能 | 说明 |
|------|------|
| 意图识别 | 基于关键词匹配的分类器（支持中英文） |
| 对话管理 | 创建/查看/删除对话，完整消息历史 |
| 智能回复 | 根据意图类型生成模板化分析回复 |

支持的意图类型：`trend`（趋势）、`comparison`（对比）、`distribution`（分布）、`overview`（概览）、`greeting`（问候）

> **注意**：当前为基于规则的简单引擎，未集成 LLM 服务。

### 5.6 报告生成

| 功能 | 状态 |
|------|------|
| CSV 报告导出 | ✅ 已实现（服务层） |
| Excel 报告导出 | ✅ 已实现（服务层） |
| 文本摘要报告 | ✅ 已实现（服务层） |
| API 路由暴露 | ❌ 待开发 |

### 5.7 数据可视化

支持 **5 种图表类型**（ECharts）：

| 图表类型 | 适用场景 |
|----------|----------|
| 柱状图 | 分类对比、趋势展示 |
| 折线图 | 时间序列、趋势变化 |
| 饼图 | 占比分布 |
| 散点图 | 相关性、分布 |
| 雷达图 | 多维度对比 |

---

## 六、API 接口一览

### 6.1 系统接口

| 方法 | 路径 | 功能 | 认证 |
|------|------|------|------|
| GET | `/` | API 版本与状态 | 无 |
| GET | `/health` | 健康检查 | 无 |

### 6.2 认证 (`/api/auth`)

| 方法 | 路径 | 功能 | 认证 |
|------|------|------|------|
| POST | `/api/auth/register` | 用户注册 | 无 |
| POST | `/api/auth/login` | 用户登录 | 无 |
| POST | `/api/auth/refresh` | 刷新 Token | 无 |
| GET | `/api/auth/me` | 当前用户信息 | 需要 |

### 6.3 项目 (`/api/projects`)

| 方法 | 路径 | 功能 | 认证 |
|------|------|------|------|
| GET | `/api/projects` | 项目列表（分页） | 需要 |
| GET | `/api/projects/{id}` | 项目详情 | 需要 |
| POST | `/api/projects` | 创建项目 | 需要 |
| PUT | `/api/projects/{id}` | 更新项目 | 需要 |
| DELETE | `/api/projects/{id}` | 删除项目 | 需要 |

### 6.4 数据集 (`/api/datasets`)

| 方法 | 路径 | 功能 | 认证 |
|------|------|------|------|
| GET | `/api/datasets` | 数据集列表 | 需要 |
| GET | `/api/datasets/{id}` | 数据集详情 | 需要 |
| POST | `/api/datasets/upload` | 上传文件 | 需要 |
| PUT | `/api/datasets/{id}` | 更新元信息 | 需要 |
| DELETE | `/api/datasets/{id}` | 删除数据集 | 需要 |
| GET | `/api/datasets/{id}/preview` | 预览数据 | 需要 |

### 6.5 分析 (`/api/analysis`)

| 方法 | 路径 | 功能 | 认证 |
|------|------|------|------|
| GET | `/api/analysis` | 分析任务列表 | 需要 |
| GET | `/api/analysis/{id}` | 分析详情 | 需要 |
| POST | `/api/analysis` | 创建分析任务 | 需要 |
| PUT | `/api/analysis/{id}` | 更新分析配置 | 需要 |
| DELETE | `/api/analysis/{id}` | 删除分析任务 | 需要 |
| POST | `/api/analysis/{id}/execute` | 手动执行分析 | 需要 |

### 6.6 聊天 (`/api/chat`)

| 方法 | 路径 | 功能 | 认证 |
|------|------|------|------|
| GET | `/api/chat/conversations` | 对话列表 | 需要 |
| GET | `/api/chat/conversations/{id}` | 对话详情 | 需要 |
| POST | `/api/chat/conversations` | 创建对话 | 需要 |
| POST | `/api/chat/messages` | 发送消息 | 需要 |
| DELETE | `/api/chat/conversations/{id}` | 删除对话 | 需要 |

---

## 七、数据库设计

### 7.1 ER 关系图

```
users (1) ──────< (N) projects
projects (1) ───< (N) datasets
projects (1) ───< (N) analyses
datasets (1) ───< (N) analyses
analyses (1) ───< (N) reports
users (1) ──────< (N) chat_conversations
projects (1) ──< (N) chat_conversations
chat_conversations (1) ─< (N) chat_messages
```

### 7.2 数据表详情

#### users（用户表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | String (UUID) | 主键 |
| username | String | 用户名（唯一） |
| email | String | 邮箱（唯一） |
| password_hash | String | bcrypt 密码哈希 |
| full_name | String | 全名 |
| role | String | 角色（默认 user） |
| is_active | Boolean | 是否激活 |
| created_at | DateTime | 创建时间 |
| updated_at | DateTime | 更新时间 |

#### projects（项目表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | String (UUID) | 主键 |
| name | String | 项目名称 |
| description | String | 描述 |
| user_id | String (FK) | 所属用户 |
| visibility | String | 可见性（默认 private） |
| tags | JSON | 标签 |
| settings | JSON | 项目设置 |
| created_at / updated_at | DateTime | 时间戳 |

#### datasets（数据集表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | String (UUID) | 主键 |
| name | String | 数据集名称 |
| project_id | String (FK) | 所属项目 |
| file_path | String | 文件路径 |
| file_type | String | 文件类型 |
| file_size | Integer | 文件大小 |
| row_count | Integer | 行数 |
| column_count | Integer | 列数 |
| column_info | JSON | 列元信息 |
| status | String | 状态（pending/ready/error） |
| created_at / updated_at | DateTime | 时间戳 |

#### analyses（分析任务表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | String (UUID) | 主键 |
| name | String | 分析名称 |
| project_id | String (FK) | 所属项目 |
| dataset_id | String (FK) | 关联数据集 |
| analysis_type | String | 分析类型 |
| config | JSON | 分析配置 |
| result | JSON | 分析结果 |
| summary | String | 分析摘要 |
| status | String | 状态（pending/running/completed/failed） |
| progress | Integer | 进度（0-100） |
| execution_time | Float | 执行耗时（秒） |
| created_at / completed_at | DateTime | 时间戳 |

#### chat_conversations（对话表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | String (UUID) | 主键 |
| user_id | String (FK) | 所属用户 |
| project_id | String (FK) | 关联项目 |
| title | String | 对话标题 |
| context | JSON | 对话上下文 |
| created_at / updated_at | DateTime | 时间戳 |

#### chat_messages（消息表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | String (UUID) | 主键 |
| conversation_id | String (FK) | 所属对话 |
| role | String | 角色（user/assistant） |
| content | String | 消息内容 |
| msg_metadata | JSON | 元数据 |
| created_at | DateTime | 创建时间 |

#### reports（报告表）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | String (UUID) | 主键 |
| analysis_id | String (FK) | 关联分析 |
| name | String | 报告名称 |
| format | String | 报告格式 |
| content | JSON | 报告内容 |
| status | String | 状态 |
| created_at / completed_at | DateTime | 时间戳 |

---

## 八、安全机制

| 机制 | 说明 |
|------|------|
| **JWT 认证** | Access Token（30分钟）+ Refresh Token（7天），HS256 算法 |
| **密码安全** | bcrypt 哈希存储 |
| **权限模型** | 基于所有者的简单权限控制（`is_project_owner`） |
| **CORS** | 可配置允许的源列表 |
| **文件上传限制** | 最大 100MB |
| **异常处理** | 统一异常体系，格式化 JSON 错误响应 |

### 自定义异常

| 异常类 | 错误码 | HTTP 状态码 |
|--------|--------|-------------|
| AuthenticationError | AUTH-001 | 401 |
| AuthorizationError | AUTH-002 | 403 |
| ResourceNotFoundError | RES-001 | 404 |
| ValidationError | VAL-001 | 400 |
| BusinessLogicError | BUS-001 | 400 |

---

## 九、前端概览

### 9.1 两套前端对比

| 维度 | `docs/frontend`（原型版） | `frontend`（正式版） |
|------|--------------------------|---------------------|
| **技术栈** | Vanilla HTML/CSS/JS | Vue 3 + Vite + Element Plus + Pinia |
| **路由** | JS 手动切换 display | Vue Router (History 模式) |
| **状态管理** | 全局 AppState 对象 | Pinia Store |
| **HTTP 客户端** | Fetch 封装 | Axios + 拦截器 |
| **UI 组件** | 手写 HTML/CSS | Element Plus |
| **认证** | auth.js（独立文件） | 路由守卫 + Pinia Store + 登录/注册页 |
| **Token 刷新** | 手动 | Axios 拦截器自动刷新 |
| **后端地址** | `localhost:8000` | `localhost:8001/api` |
| **项目管理** | 无独立页面 | 独立 /projects 路由 |

### 9.2 页面列表

| 页面 | 功能 |
|------|------|
| 首页 | 欢迎界面 + 快捷操作入口 |
| 数据导入 | 文件上传（拖拽）+ 统计卡片 + 导入列表 |
| 数据分析 | 6种分析类型 + 参数配置 + 结果图表 |
| 数据可视化 | 5种图表类型切换 |
| 报告生成 | 模板选择 + 导出格式 |
| AI 助手 | 聊天对话界面 |
| 项目管理 | 项目 CRUD（仅正式版） |
| 登录/注册 | 用户认证（仅正式版） |

### 9.3 设计风格

- **主色调**：靛蓝色 `#4F46E5`（Tailwind Indigo）
- **布局**：左侧固定侧边栏（260px）+ 右侧主内容区
- **组件风格**：圆角 8-10px，轻阴影，hover 过渡动画
- **字体**：系统字体栈

---

## 十、部署方案

### 10.1 Docker Compose（本地开发）

```bash
cd backend
docker-compose up --build
```

| 服务 | 端口 | 说明 |
|------|------|------|
| backend | 8000 | FastAPI + Gunicorn（4 workers） |
| frontend | 3000 | Nginx 静态服务 + API 反向代理 |

### 10.2 手动启动（开发模式）

```bash
# 后端
cd backend && venv\Scripts\activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 前端原型版
cd docs/frontend && python -m http.server 3000

# 前端正式版
cd frontend && npm install && npm run dev
```

### 10.3 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `SECRET_KEY` | `your-super-secret-key` | JWT 密钥（**生产必改**） |
| `DATABASE_URL` | `sqlite:///./datamind.db` | 数据库连接 |
| `UPLOAD_DIR` | `./uploads` | 上传目录 |
| `DEBUG` | `True` | 调试模式 |
| `MAX_UPLOAD_SIZE` | `104857600` (100MB) | 最大上传大小 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Token 有效期 |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | 刷新 Token 有效期 |

---

## 十一、待开发 / 已知限制

| 模块 | 状态 | 说明 |
|------|------|------|
| 报告 API 路由 | ❌ 待开发 | `reports.py` 为空，服务层已实现 |
| 速率限制 | ❌ 待开发 | `rate_limiter.py` 为空 |
| 缓存 | ❌ 待开发 | `cache.py` 为空 |
| LLM 集成 | ❌ 待开发 | AI 对话为关键词匹配，未接入大模型 |
| 数据库迁移 | ⚠️ 未使用 | 依赖 ORM 自动建表，未引入 Alembic |
| CI/CD | ⚠️ 待配置 | GitHub Actions 和生产 Compose 文件为空 |
| 前端部署配置 | ⚠️ 位置异常 | Dockerfile/nginx.conf 在 docs/frontend 但服务 frontend |
