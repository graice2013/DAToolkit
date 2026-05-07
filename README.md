# DataMind - 智能数据分析平台

一个完整的智能数据分析平台，支持传统拖拽分析和AI对话式分析两种模式。

## 项目结构

```
DAToolkit/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   ├── requirements.txt
│   └── .env.example
├── docs/
│   ├── frontend/
│   └── 文档...
└── README.md
```

## 快速开始

### 1. 后端设置

```bash
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境 (Windows)
venv\Scripts\activate
# 激活虚拟环境 (Linux/Mac)
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 复制环境变量文件
cp .env.example .env

# 启动后端服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端API将在 http://localhost:8000 运行

API文档: http://localhost:8000/docs

### 2. 前端设置

```bash
cd docs/frontend

# 使用浏览器打开
# 方法1: 直接双击 index.html
# 方法2: 使用本地服务器 (推荐)
python -m http.server 3000
# 然后在浏览器中访问 http://localhost:3000
```

## 功能特性

### 1. 用户认证
- 用户注册
- 用户登录
- JWT Token认证
- Token刷新

### 2. 项目管理
- 创建项目
- 查看项目列表
- 更新项目信息
- 删除项目

### 3. 数据管理
- 数据上传 (支持CSV, Excel格式)
- 数据预览
- 数据元信息自动提取
- 数据删除

### 4. 数据分析
- 趋势分析
- 对比分析
- 分布分析
- 相关性分析
- 回归分析
- 聚类分析

### 5. 数据可视化
- 柱状图
- 折线图
- 饼图
- 散点图
- 雷达图

### 6. AI对话助手
- 自然语言交互
- 意图识别
- 自动分析建议
- 对话历史管理

## API接口说明

### 认证接口
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `POST /api/auth/refresh` - 刷新Token
- `GET /api/auth/me` - 获取当前用户信息

### 项目接口
- `GET /api/projects` - 获取项目列表
- `POST /api/projects` - 创建项目
- `GET /api/projects/{id}` - 获取项目详情
- `PUT /api/projects/{id}` - 更新项目
- `DELETE /api/projects/{id}` - 删除项目

### 数据接口
- `GET /api/datasets` - 获取数据集列表
- `POST /api/datasets/upload` - 上传数据集
- `GET /api/datasets/{id}` - 获取数据集详情
- `GET /api/datasets/{id}/preview` - 预览数据集
- `PUT /api/datasets/{id}` - 更新数据集
- `DELETE /api/datasets/{id}` - 删除数据集

### 分析接口
- `GET /api/analysis?project_id={id}` - 获取分析列表
- `POST /api/analysis` - 创建分析
- `GET /api/analysis/{id}` - 获取分析详情
- `POST /api/analysis/{id}/execute` - 执行分析
- `PUT /api/analysis/{id}` - 更新分析
- `DELETE /api/analysis/{id}` - 删除分析

### 对话接口
- `GET /api/chat/conversations` - 获取对话列表
- `POST /api/chat/conversations` - 创建对话
- `GET /api/chat/conversations/{id}` - 获取对话详情
- `POST /api/chat/messages` - 发送消息
- `DELETE /api/chat/conversations/{id}` - 删除对话

## 技术栈

### 后端
- FastAPI - Web框架
- SQLAlchemy - ORM
- Pandas - 数据处理
- NumPy - 数值计算
- Scikit-learn - 机器学习
- Pydantic - 数据验证
- JWT - 认证
- Uvicorn - ASGI服务器

### 前端
- HTML5 - 结构
- CSS3 - 样式
- JavaScript (ES6+) - 逻辑
- ECharts 5 - 可视化
- 无框架依赖

## 数据库

默认使用SQLite (开发环境)，生产环境建议使用PostgreSQL或MySQL。

数据库文件位置: `backend/datamind.db` (自动创建)

## 使用流程

1. **创建账号** - 注册并登录
2. **创建项目** - 为你的分析创建项目
3. **上传数据** - 上传你的数据文件 (CSV/Excel)
4. **开始分析** - 使用传统分析或AI对话助手
5. **查看结果** - 可视化展示分析结果

## 开发说明

### 后端开发

项目采用分层架构:
- `models/` - 数据库模型
- `schemas/` - Pydantic模式
- `api/` - API路由
- `services/` - 业务逻辑
- `core/` - 核心功能 (安全等)

### 前端开发

前端采用模块化架构:
- `api.js` - API客户端
- `app.js` - 应用主逻辑

## 环境变量

参考 `.env.example` 文件配置:

```env
APP_NAME=DataMind
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
DATABASE_URL=sqlite:///./datamind.db
UPLOAD_DIR=./uploads
```

## 许可证

MIT License
