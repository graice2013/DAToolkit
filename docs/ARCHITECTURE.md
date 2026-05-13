# DataMind 项目架构文档

## 项目概述

DataMind 是一个智能数据分析平台，采用前后端分离架构。

- **后端**: FastAPI (Python) - 提供 RESTful API
- **前端**: Vanilla JavaScript + ECharts - 单页应用
- **数据库**: SQLite (开发) / PostgreSQL (生产)

## 目录结构

```
DAToolkit/
├── backend/                    # 后端服务
│   ├── app/                    # 应用核心代码
│   │   ├── api/                # API 路由层
│   │   │   ├── v1/             # API v1 版本
│   │   │   │   ├── __init__.py # v1 路由聚合
│   │   │   │   └── endpoints/  # API 端点实现
│   │   │   │       ├── auth.py       # 认证接口
│   │   │   │       ├── projects.py   # 项目管理
│   │   │   │       ├── datasets.py   # 数据集管理
│   │   │   │       ├── analysis.py   # 数据分析
│   │   │   │       ├── chat.py       # AI 对话
│   │   │   │       ├── reports.py    # 报告管理
│   │   │   │       ├── charts.py     # 图表生成
│   │   │   │       └── system.py     # 系统管理
│   │   │   └── deps.py         # 依赖注入
│   │   ├── core/               # 核心功能层
│   │   │   ├── security.py     # JWT/密码安全
│   │   │   ├── logging.py      # 日志配置
│   │   │   ├── exceptions.py   # 自定义异常
│   │   │   ├── dependencies.py # 依赖注入实现
│   │   │   └── cache.py        # 缓存管理
│   │   ├── models/             # 数据模型层 (SQLAlchemy)
│   │   ├── schemas/            # 数据验证层 (Pydantic)
│   │   ├── services/           # 业务逻辑层
│   │   ├── visualization/      # 可视化层
│   │   ├── config.py           # 应用配置
│   │   ├── database.py         # 数据库连接
│   │   └── main.py             # 应用入口
│   ├── tests/                  # 测试文件
│   ├── migrations/             # 数据库迁移
│   ├── scripts/                # 工具脚本
│   ├── requirements.txt        # Python 依赖
│   └── Dockerfile              # Docker 镜像
│
├── docs/                       # 文档与前端
│   ├── frontend/               # 前端应用
│   │   ├── js/                 # JavaScript 模块
│   │   │   ├── api-client.js   # API 客户端
│   │   │   ├── modules/        # 功能模块
│   │   │   │   ├── state-manager.js  # 状态管理
│   │   │   │   ├── ui-utils.js       # UI 工具
│   │   │   │   └── chart-manager.js  # 图表管理
│   │   │   └── pages/          # 页面模块
│   │   ├── css/                # 样式文件
│   │   ├── assets/             # 静态资源
│   │   └── index.html          # 入口页面
│   └── ARCHITECTURE.md         # 架构文档
│
├── .github/                    # GitHub CI/CD
├── docker-compose.yml          # Docker 编排
└── README.md                   # 项目说明
```

## API 设计规范

### 版本控制

API 采用版本化设计，当前版本为 v1：

```
/api/v1/auth          # 认证
/api/v1/projects      # 项目
/api/v1/datasets      # 数据集
/api/v1/analysis      # 数据分析
/api/v1/chat          # AI 对话
/api/v1/reports       # 报告
/api/v1/charts        # 图表
/api/v1/system        # 系统
```

### 响应格式

统一响应格式：

```json
{
  "success": true,
  "message": "操作成功",
  "data": { ... }
}
```

错误响应：

```json
{
  "success": false,
  "message": "错误描述",
  "error_code": "ERR-001"
}
```

### 命名规范

- **文件命名**: 小写下划线（snake_case）
  - `user_service.py`
  - `auth.py`

- **类命名**: 大驼峰（PascalCase）
  - `UserService`
  - `ApiClient`

- **函数/变量**: 小写下划线（snake_case）
  - `get_user_by_id()`
  - `access_token`

- **常量**: 大写下划线（UPPER_SNAKE_CASE）
  - `API_BASE_URL`
  - `MAX_UPLOAD_SIZE`

## 前端架构

### 模块划分

```
js/
├── api-client.js       # API 通信层
├── modules/            # 核心模块
│   ├── state-manager.js    # 状态管理
│   ├── ui-utils.js         # UI 工具
│   └── chart-manager.js    # 图表管理
└── pages/              # 页面模块
    ├── welcome.js
    ├── projects.js
    ├── datasets.js
    └── ...
```

### 状态管理

使用自定义 StateManager 进行全局状态管理：

```javascript
// 获取状态
const user = stateManager.get('auth.user');

// 设置状态
stateManager.set('auth.user', userData);

// 订阅变更
const unsubscribe = stateManager.subscribe('auth.user', (newVal, oldVal) => {
    console.log('User changed:', newVal);
});
```

## 数据库设计

### 实体关系

```
User (1) ----< (*) Project
Project (1) ----< (*) Dataset
Project (1) ----< (*) Analysis
Project (1) ----< (*) ChatConversation
Dataset (1) ----< (*) Analysis
Analysis (1) ----< (*) Report
ChatConversation (1) ----< (*) ChatMessage
```

## 开发规范

### 代码风格

- **Python**: 遵循 PEP 8，使用类型提示
- **JavaScript**: ES6+，使用 JSDoc 注释
- **CSS**: 使用 CSS 变量，BEM 命名规范

### 提交规范

提交信息格式：

```
<type>(<scope>): <subject>

<body>

<footer>
```

类型：
- `feat`: 新功能
- `fix`: 修复
- `docs`: 文档
- `style`: 格式
- `refactor`: 重构
- `test`: 测试
- `chore`: 构建/工具

## 部署架构

### Docker 部署

```yaml
# docker-compose.yml
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://...
  
  frontend:
    build: ./docs/frontend
    ports:
      - "3000:80"
    depends_on:
      - backend
```

### 环境变量

```bash
# .env
APP_NAME=DataMind
APP_VERSION=1.0.0
ENVIRONMENT=production
SECRET_KEY=your-secret-key
DATABASE_URL=postgresql://user:pass@localhost/datamind
```

## 扩展计划

### 未来版本

- **v1.1**: 添加 WebSocket 实时通知
- **v1.2**: 支持多语言 (i18n)
- **v2.0**: 引入微服务架构

### 技术债务

- [ ] 完善单元测试覆盖
- [ ] 添加 API 限流
- [ ] 实现数据缓存层
- [ ] 优化大数据集处理
