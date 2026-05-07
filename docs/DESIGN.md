# DataMind - 智能数据分析平台 - 设计文档

## 1. 架构设计

### 1.1 整体架构

采用经典的三层架构：
- **表现层**：前端应用，负责用户交互和数据展示
- **业务逻辑层**：后端API服务，处理业务逻辑
- **数据层**：数据库和文件存储

```
┌─────────────────────────────────────────────────────────────┐
│                    表现层 (Frontend)                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ 用户认证 │  │ 项目管理 │  │ 数据分析 │  │ AI助手   │   │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘   │
└───────┼─────────────┼─────────────┼─────────────┼─────────┘
        │             │             │             │
        ▼             ▼             ▼             ▼
┌─────────────────────────────────────────────────────────────┐
│                    业务逻辑层 (Backend)                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ Auth API │  │ Proj API │  │ Data API │  │ Chat API │   │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘   │
│       │             │             │             │          │
│  ┌────▼─────┐  ┌────▼─────┐  ┌────▼─────┐                │
│  │ Services │  │ Security │  │ Analysis │                │
│  └────┬─────┘  └────┬─────┘  └────┬─────┘                │
└───────┼─────────────┼─────────────┼───────────────────────┘
        │             │             │
        ▼             ▼             ▼
┌─────────────────────────────────────────────────────────────┐
│                    数据层 (Data Layer)                      │
│  ┌──────────────────┐      ┌──────────────────┐           │
│  │   SQLite/PG DB   │      │   文件存储       │           │
│  │ (用户/项目/数据)  │      │ (上传文件)      │           │
│  └──────────────────┘      └──────────────────┘           │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 模块划分

| 模块 | 职责 | 状态 |
| :--- | :--- | :--- |
| `auth` | 用户认证与授权 | 已实现 |
| `projects` | 项目管理 | 已实现 |
| `datasets` | 数据集管理 | 已实现 |
| `analysis` | 数据分析引擎 | 已实现 |
| `chat` | AI对话助手 | 已实现 |
| `reports` | 报告生成 | 待完善 |

### 1.3 核心流程图

#### 用户登录流程

```mermaid
sequenceDiagram
    participant Client as 前端
    participant API as Auth API
    participant Service as UserService
    participant DB as Database

    Client->>API: POST /api/auth/login
    API->>Service: authenticate_user(username, password)
    Service->>DB: 查询用户
    DB-->>Service: 返回用户记录
    Service-->>API: 返回用户对象
    API->>API: 生成JWT Token
    API-->>Client: 返回Token和用户信息
```

#### 数据分析流程

```mermaid
sequenceDiagram
    participant Client as 前端
    participant API as Analysis API
    participant Service as AnalysisService
    participant DataService as DatasetService
    participant DB as Database

    Client->>API: POST /api/analysis
    API->>Service: create_analysis(analysis_data)
    Service->>DataService: get_dataset(project_id)
    DataService->>DB: 查询数据集
    DB-->>DataService: 返回数据集
    DataService-->>Service: 返回数据
    Service->>Service: 执行分析算法
    Service-->>API: 返回分析结果
    API-->>Client: 返回分析结果
```

---

## 2. 技术选型

### 2.1 后端技术栈

| 分类 | 技术 | 版本 | 选型理由 |
| :--- | :--- | :--- | :--- |
| 语言 | Python | 3.13 | 成熟稳定，数据分析生态完善 |
| 框架 | FastAPI | 0.112+ | 高性能，自动API文档，类型安全 |
| ORM | SQLAlchemy | 2.0+ | 强大的ORM，支持多种数据库 |
| 认证 | python-jose | 3.3+ | JWT Token生成与验证 |
| 密码 | passlib | 1.7+ | 安全的密码哈希 |
| 数据处理 | pandas | 2.2+ | 强大的数据处理能力 |
| 数值计算 | numpy | 1.26+ | 高效的数值计算 |
| 机器学习 | scikit-learn | 1.5+ | 丰富的分析算法 |

### 2.2 前端技术栈

| 分类 | 技术 | 版本 | 选型理由 |
| :--- | :--- | :--- | :--- |
| 框架 | Vue.js | 3.4+ | 轻量级，响应式设计，学习曲线平缓 |
| UI组件 | Element Plus | 2.6+ | 丰富的组件库，支持Vue 3 |
| 可视化 | ECharts | 5.5+ | 强大的图表库，支持多种图表类型 |
| HTTP客户端 | Axios | 1.6+ | 成熟的HTTP客户端库 |
| 状态管理 | Pinia | 2.1+ | Vue官方状态管理 |

### 2.3 数据库技术栈

| 环境 | 数据库 | 选型理由 |
| :--- | :--- | :--- |
| 开发 | SQLite | 轻量级，无需额外部署，适合开发测试 |
| 生产 | PostgreSQL | 高性能，支持复杂查询，适合大数据量 |

---

## 3. 数据库设计

### 3.1 实体关系图

```mermaid
erDiagram
    USERS ||--o{ PROJECTS : owns
    PROJECTS ||--o{ DATASETS : contains
    PROJECTS ||--o{ ANALYSIS : has
    PROJECTS ||--o{ CONVERSATIONS : has
    CONVERSATIONS ||--o{ MESSAGES : contains
    DATASETS ||--o{ ANALYSIS : uses

    USERS {
        string id PK "用户ID"
        string username UK "用户名"
        string email UK "邮箱"
        string password_hash "密码哈希"
        string full_name "全名"
        string role "角色"
        boolean is_active "是否激活"
        datetime created_at "创建时间"
        datetime updated_at "更新时间"
    }

    PROJECTS {
        string id PK "项目ID"
        string name "项目名称"
        string description "项目描述"
        string user_id FK "所属用户ID"
        datetime created_at "创建时间"
        datetime updated_at "更新时间"
    }

    DATASETS {
        string id PK "数据集ID"
        string name "数据集名称"
        string file_path "文件路径"
        string file_type "文件类型"
        integer rows "行数"
        integer cols "列数"
        json columns "列信息"
        string project_id FK "所属项目ID"
        string status "状态"
        datetime created_at "创建时间"
    }

    ANALYSIS {
        string id PK "分析ID"
        string name "分析名称"
        string analysis_type "分析类型"
        json config "配置参数"
        json result "分析结果"
        string project_id FK "所属项目ID"
        string dataset_id FK "使用数据集"
        string status "状态"
        datetime created_at "创建时间"
        datetime executed_at "执行时间"
    }

    CONVERSATIONS {
        string id PK "对话ID"
        string title "对话标题"
        string project_id FK "所属项目ID"
        datetime created_at "创建时间"
    }

    MESSAGES {
        string id PK "消息ID"
        string content "消息内容"
        string role "角色(bot/user)"
        string conversation_id FK "所属对话ID"
        datetime created_at "创建时间"
    }
```

### 3.2 数据表详细设计

#### users 表

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| id | VARCHAR(36) | PRIMARY KEY | UUID格式 |
| username | VARCHAR(50) | UNIQUE, NOT NULL | 用户名 |
| email | VARCHAR(100) | UNIQUE, NOT NULL | 邮箱 |
| password_hash | VARCHAR(255) | NOT NULL | bcrypt哈希 |
| full_name | VARCHAR(100) | NULL | 全名 |
| role | VARCHAR(20) | DEFAULT 'user' | 角色 |
| is_active | BOOLEAN | DEFAULT TRUE | 是否激活 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | NULL | 更新时间 |

#### projects 表

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| id | VARCHAR(36) | PRIMARY KEY | UUID格式 |
| name | VARCHAR(100) | NOT NULL | 项目名称 |
| description | TEXT | NULL | 项目描述 |
| user_id | VARCHAR(36) | FOREIGN KEY | 用户ID |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | NULL | 更新时间 |

#### datasets 表

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| id | VARCHAR(36) | PRIMARY KEY | UUID格式 |
| name | VARCHAR(200) | NOT NULL | 数据集名称 |
| file_path | VARCHAR(500) | NOT NULL | 文件路径 |
| file_type | VARCHAR(20) | NOT NULL | 文件类型 |
| rows | INTEGER | NULL | 行数 |
| cols | INTEGER | NULL | 列数 |
| columns | JSON | NULL | 列信息 |
| project_id | VARCHAR(36) | FOREIGN KEY | 项目ID |
| status | VARCHAR(20) | DEFAULT 'uploading' | 状态 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |

#### analysis 表

| 字段名 | 类型 | 约束 | 说明 |
| :--- | :--- | :--- | :--- |
| id | VARCHAR(36) | PRIMARY KEY | UUID格式 |
| name | VARCHAR(100) | NOT NULL | 分析名称 |
| analysis_type | VARCHAR(50) | NOT NULL | 分析类型 |
| config | JSON | NOT NULL | 配置参数 |
| result | JSON | NULL | 分析结果 |
| project_id | VARCHAR(36) | FOREIGN KEY | 项目ID |
| dataset_id | VARCHAR(36) | FOREIGN KEY | 数据集ID |
| status | VARCHAR(20) | DEFAULT 'pending' | 状态 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| executed_at | DATETIME | NULL | 执行时间 |

### 3.3 索引设计

| 表名 | 索引字段 | 类型 | 说明 |
| :--- | :--- | :--- | :--- |
| users | username | UNIQUE | 加速用户名查询 |
| users | email | UNIQUE | 加速邮箱查询 |
| projects | user_id | INDEX | 加速用户项目查询 |
| datasets | project_id | INDEX | 加速项目数据集查询 |
| analysis | project_id | INDEX | 加速项目分析查询 |
| conversations | project_id | INDEX | 加速项目对话查询 |
| messages | conversation_id | INDEX | 加速对话消息查询 |

---

## 4. API设计

### 4.1 认证接口

| 方法 | 路径 | 描述 | 认证 |
| :--- | :--- | :--- | :--- |
| POST | `/api/auth/register` | 用户注册 | 否 |
| POST | `/api/auth/login` | 用户登录 | 否 |
| POST | `/api/auth/refresh` | 刷新Token | 否 |
| GET | `/api/auth/me` | 获取当前用户 | 是 |

#### POST /api/auth/register

请求体：
```json
{
    "username": "string",
    "email": "string",
    "password": "string",
    "full_name": "string (可选)"
}
```

响应体：
```json
{
    "success": true,
    "message": "User created successfully",
    "data": {
        "user_id": "string"
    }
}
```

#### POST /api/auth/login

请求体：
```json
{
    "username": "string",
    "password": "string"
}
```

响应体：
```json
{
    "success": true,
    "data": {
        "access_token": "string",
        "refresh_token": "string",
        "token_type": "bearer",
        "user": {
            "id": "string",
            "username": "string",
            "email": "string",
            "full_name": "string",
            "role": "string"
        }
    }
}
```

### 4.2 项目接口

| 方法 | 路径 | 描述 | 认证 |
| :--- | :--- | :--- | :--- |
| GET | `/api/projects` | 获取项目列表 | 是 |
| POST | `/api/projects` | 创建项目 | 是 |
| GET | `/api/projects/{id}` | 获取项目详情 | 是 |
| PUT | `/api/projects/{id}` | 更新项目 | 是 |
| DELETE | `/api/projects/{id}` | 删除项目 | 是 |

#### POST /api/projects

请求体：
```json
{
    "name": "string",
    "description": "string (可选)"
}
```

响应体：
```json
{
    "success": true,
    "data": {
        "id": "string",
        "name": "string",
        "description": "string",
        "user_id": "string",
        "created_at": "datetime"
    }
}
```

### 4.3 数据集接口

| 方法 | 路径 | 描述 | 认证 |
| :--- | :--- | :--- | :--- |
| GET | `/api/datasets` | 获取数据集列表 | 是 |
| POST | `/api/datasets/upload` | 上传数据集 | 是 |
| GET | `/api/datasets/{id}` | 获取数据集详情 | 是 |
| GET | `/api/datasets/{id}/preview` | 预览数据集 | 是 |
| DELETE | `/api/datasets/{id}` | 删除数据集 | 是 |

#### POST /api/datasets/upload

Content-Type: `multipart/form-data`

| 字段 | 类型 | 说明 |
| :--- | :--- | :--- |
| file | File | 数据文件 |
| project_id | string | 项目ID |

响应体：
```json
{
    "success": true,
    "data": {
        "id": "string",
        "name": "string",
        "file_path": "string",
        "file_type": "string",
        "rows": "integer",
        "cols": "integer",
        "columns": "json",
        "project_id": "string",
        "status": "string",
        "created_at": "datetime"
    }
}
```

### 4.4 分析接口

| 方法 | 路径 | 描述 | 认证 |
| :--- | :--- | :--- | :--- |
| GET | `/api/analysis` | 获取分析列表 | 是 |
| POST | `/api/analysis` | 创建分析 | 是 |
| GET | `/api/analysis/{id}` | 获取分析详情 | 是 |
| POST | `/api/analysis/{id}/execute` | 执行分析 | 是 |
| DELETE | `/api/analysis/{id}` | 删除分析 | 是 |

#### POST /api/analysis

请求体：
```json
{
    "name": "string",
    "analysis_type": "string (trend/comparison/distribution/correlation/prediction/clustering)",
    "project_id": "string",
    "dataset_id": "string",
    "config": {
        "x_field": "string",
        "y_field": "string",
        "group_field": "string (可选)",
        "time_range": "string (可选)"
    }
}
```

响应体：
```json
{
    "success": true,
    "data": {
        "id": "string",
        "name": "string",
        "analysis_type": "string",
        "config": "json",
        "result": "json",
        "project_id": "string",
        "dataset_id": "string",
        "status": "string",
        "created_at": "datetime",
        "executed_at": "datetime"
    }
}
```

### 4.5 对话接口

| 方法 | 路径 | 描述 | 认证 |
| :--- | :--- | :--- | :--- |
| GET | `/api/chat/conversations` | 获取对话列表 | 是 |
| POST | `/api/chat/conversations` | 创建对话 | 是 |
| GET | `/api/chat/conversations/{id}` | 获取对话详情 | 是 |
| POST | `/api/chat/messages` | 发送消息 | 是 |
| DELETE | `/api/chat/conversations/{id}` | 删除对话 | 是 |

#### POST /api/chat/messages

请求体：
```json
{
    "content": "string",
    "conversation_id": "string (可选)",
    "project_id": "string (可选)"
}
```

响应体：
```json
{
    "success": true,
    "data": {
        "id": "string",
        "content": "string",
        "role": "bot",
        "conversation_id": "string",
        "created_at": "datetime"
    }
}
```

### 4.6 统一响应格式

成功响应：
```json
{
    "success": true,
    "message": "string (可选)",
    "data": "any"
}
```

失败响应：
```json
{
    "success": false,
    "message": "错误描述",
    "error_code": "string (可选)"
}
```

---

## 5. 安全设计

### 5.1 认证机制

- 使用JWT Token进行身份认证
- Access Token有效期：30分钟
- Refresh Token有效期：7天
- Token存储在HTTP-only Cookie中（推荐）或LocalStorage

### 5.2 密码安全

- 使用bcrypt算法加密密码
- 密码最小长度：8位
- 密码复杂度要求：包含大小写字母、数字、特殊字符

### 5.3 权限控制

- 基于角色的访问控制（RBAC）
- 目前支持角色：`admin`（管理员）、`user`（普通用户）
- 用户只能访问自己创建的资源

### 5.4 输入验证

- 使用Pydantic进行请求参数验证
- 文件上传限制：最大100MB
- 文件类型白名单：`.csv`, `.xlsx`, `.xls`, `.json`

### 5.5 其他安全措施

- 防止SQL注入（SQLAlchemy参数化查询）
- 防止XSS攻击（前端转义）
- 防止CSRF攻击（使用Token验证）
- 配置CORS策略

---

## 6. 部署设计

### 6.1 开发环境

```bash
# 后端
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# 前端
cd frontend
npm install
npm run dev
```

### 6.2 生产环境

使用Docker Compose部署：

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:password@db:5432/datamind
    depends_on:
      - db

  db:
    image: postgres:15
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=datamind
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
```

### 6.3 环境变量配置

| 变量名 | 说明 | 默认值 |
| :--- | :--- | :--- |
| APP_NAME | 应用名称 | DataMind |
| SECRET_KEY | JWT密钥 | your-secret-key |
| ALGORITHM | JWT算法 | HS256 |
| ACCESS_TOKEN_EXPIRE_MINUTES | Token有效期 | 30 |
| DATABASE_URL | 数据库连接 | sqlite:///./datamind.db |
| UPLOAD_DIR | 文件上传目录 | ./uploads |

---

## 附录：错误码定义

| 错误码 | 描述 |
| :--- | :--- |
| AUTH-001 | 用户不存在 |
| AUTH-002 | 密码错误 |
| AUTH-003 | Token无效 |
| AUTH-004 | Token过期 |
| AUTH-005 | 用户已存在 |
| PROJ-001 | 项目不存在 |
| DATA-001 | 数据集不存在 |
| DATA-002 | 文件类型不支持 |
| DATA-003 | 文件大小超出限制 |
| ANAL-001 | 分析不存在 |