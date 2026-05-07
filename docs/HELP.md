# DataMind - 智能数据分析平台 - 帮助文档

## 目录

1. [快速开始](#1-快速开始)
2. [用户指南](#2-用户指南)
3. [API文档](#3-api文档)
4. [部署指南](#4-部署指南)
5. [常见问题](#5-常见问题)

---

## 1. 快速开始

### 1.1 系统要求

- Python 3.10+
- Node.js 18+
- SQLite（开发环境）/ PostgreSQL（生产环境）

### 1.2 安装步骤

#### 后端安装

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

#### 前端安装

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

### 1.3 访问地址

- API服务：http://localhost:8000
- API文档：http://localhost:8000/docs
- 前端应用：http://localhost:5173

---

## 2. 用户指南

### 2.1 注册与登录

1. 访问 http://localhost:5173
2. 点击"立即注册"创建账户
3. 使用注册的账号密码登录

### 2.2 创建项目

1. 登录后点击右上角"新建项目"按钮
2. 填写项目名称和描述
3. 点击"创建"按钮

### 2.3 上传数据

1. 选择一个项目
2. 进入"数据导入"页面
3. 拖拽文件到上传区域或点击上传
4. 支持格式：CSV、Excel(.xlsx/.xls)、JSON

### 2.4 数据分析

1. 进入"数据分析"页面
2. 选择分析类型（趋势分析、对比分析等）
3. 配置分析参数
4. 点击"开始分析"

### 2.5 数据可视化

1. 进入"数据可视化"页面
2. 选择图表类型（柱状图、折线图等）
3. 配置图表样式
4. 点击"保存"或"导出图片"

### 2.6 AI助手

1. 进入"AI助手"页面
2. 在输入框中输入问题或需求
3. AI助手会自动分析并返回结果

### 2.7 生成报告

1. 进入"报告生成"页面
2. 选择报告模板和导出格式
3. 选择包含内容
4. 点击"生成报告"

---

## 3. API文档

### 3.1 认证接口

#### POST /api/auth/register

注册新用户

**请求体：**
```json
{
    "username": "string",
    "email": "string",
    "password": "string",
    "full_name": "string (可选)"
}
```

**响应：**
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

用户登录

**请求体：**
```json
{
    "username": "string",
    "password": "string"
}
```

**响应：**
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

#### GET /api/auth/me

获取当前用户信息

**请求头：**
```
Authorization: Bearer <access_token>
```

**响应：**
```json
{
    "success": true,
    "data": {
        "id": "string",
        "username": "string",
        "email": "string",
        "full_name": "string",
        "role": "string"
    }
}
```

### 3.2 项目接口

#### GET /api/projects

获取项目列表

**请求头：**
```
Authorization: Bearer <access_token>
```

**响应：**
```json
{
    "success": true,
    "data": {
        "items": [...],
        "total": 10
    }
}
```

#### POST /api/projects

创建项目

**请求头：**
```
Authorization: Bearer <access_token>
```

**请求体：**
```json
{
    "name": "string",
    "description": "string (可选)"
}
```

**响应：**
```json
{
    "success": true,
    "message": "Project created successfully",
    "data": {...}
}
```

#### GET /api/projects/{id}

获取项目详情

**请求头：**
```
Authorization: Bearer <access_token>
```

**响应：**
```json
{
    "success": true,
    "data": {...}
}
```

#### PUT /api/projects/{id}

更新项目

**请求头：**
```
Authorization: Bearer <access_token>
```

**请求体：**
```json
{
    "name": "string",
    "description": "string"
}
```

#### DELETE /api/projects/{id}

删除项目

**请求头：**
```
Authorization: Bearer <access_token>
```

### 3.3 数据集接口

#### GET /api/datasets?project_id={id}

获取数据集列表

**请求头：**
```
Authorization: Bearer <access_token>
```

**响应：**
```json
{
    "success": true,
    "data": {
        "items": [...],
        "total": 10
    }
}
```

#### POST /api/datasets/upload

上传数据集

**请求头：**
```
Authorization: Bearer <access_token>
Content-Type: multipart/form-data
```

**请求体：**
| 字段 | 类型 | 说明 |
|------|------|------|
| file | File | 数据文件 |
| project_id | string | 项目ID |
| name | string | 数据集名称（可选） |
| description | string | 描述（可选） |

**响应：**
```json
{
    "success": true,
    "message": "Dataset uploaded successfully",
    "data": {...}
}
```

#### GET /api/datasets/{id}

获取数据集详情

**请求头：**
```
Authorization: Bearer <access_token>
```

#### GET /api/datasets/{id}/preview?limit=100

预览数据集内容

**请求头：**
```
Authorization: Bearer <access_token>
```

**响应：**
```json
{
    "success": true,
    "data": {
        "columns": [...],
        "data": [...]
    }
}
```

#### DELETE /api/datasets/{id}

删除数据集

**请求头：**
```
Authorization: Bearer <access_token>
```

### 3.4 分析接口

#### GET /api/analysis?project_id={id}

获取分析列表

**请求头：**
```
Authorization: Bearer <access_token>
```

#### POST /api/analysis

创建分析

**请求头：**
```
Authorization: Bearer <access_token>
```

**请求体：**
```json
{
    "name": "string",
    "analysis_type": "string (trend/comparison/distribution/correlation/regression/clustering)",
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

**响应：**
```json
{
    "success": true,
    "message": "Analysis created successfully",
    "data": {...}
}
```

#### POST /api/analysis/{id}/execute

执行分析

**请求头：**
```
Authorization: Bearer <access_token>
```

**响应：**
```json
{
    "success": true,
    "message": "Analysis execution started",
    "data": {...}
}
```

### 3.5 对话接口

#### POST /api/chat/messages

发送消息

**请求头：**
```
Authorization: Bearer <access_token>
```

**请求体：**
```json
{
    "content": "string",
    "conversation_id": "string (可选)",
    "project_id": "string (可选)"
}
```

**响应：**
```json
{
    "success": true,
    "data": {
        "conversation_id": "string",
        "content": "string",
        "actions": [...]
    }
}
```

### 3.6 统一响应格式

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
    "error_code": "string"
}
```

---

## 4. 部署指南

### 4.1 使用 Docker

#### 构建镜像

```bash
cd backend
docker build -t datamind-backend .
```

#### 运行容器

```bash
docker run -d \
  -p 8000:8000 \
  -e DATABASE_URL=sqlite:///./datamind.db \
  -e SECRET_KEY=your-secret-key \
  datamind-backend
```

#### Docker Compose

创建 `docker-compose.yml`：

```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=sqlite:///./datamind.db
      - SECRET_KEY=your-secret-key
    volumes:
      - ./backend/uploads:/app/uploads
      - ./backend/datamind.db:/app/datamind.db

  frontend:
    build: ./frontend
    ports:
      - "5173:5173"
    depends_on:
      - backend
```

运行：
```bash
docker-compose up -d
```

### 4.2 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| APP_NAME | 应用名称 | DataMind |
| SECRET_KEY | JWT密钥 | your-secret-key |
| ALGORITHM | JWT算法 | HS256 |
| ACCESS_TOKEN_EXPIRE_MINUTES | Token有效期（分钟） | 30 |
| DATABASE_URL | 数据库连接 | sqlite:///./datamind.db |
| UPLOAD_DIR | 文件上传目录 | ./uploads |
| BACKEND_CORS_ORIGINS | CORS允许的来源 | ["http://localhost:3000"] |

---

## 5. 常见问题

### 5.1 登录失败

**问题：** 登录时提示"Incorrect username or password"

**解决方案：**
1. 检查用户名和密码是否正确
2. 确保已完成注册
3. 检查网络连接

### 5.2 数据上传失败

**问题：** 上传文件时失败

**解决方案：**
1. 检查文件格式是否支持（CSV、Excel、JSON）
2. 检查文件大小是否超过限制（100MB）
3. 确保已选择项目

### 5.3 分析执行失败

**问题：** 分析执行时提示错误

**解决方案：**
1. 检查数据集是否已上传并处理完成
2. 检查分析配置参数是否正确
3. 查看错误信息了解具体原因

### 5.4 API调用失败

**问题：** 前端无法连接后端API

**解决方案：**
1. 检查后端服务是否正常运行
2. 检查API地址配置是否正确
3. 检查CORS配置

### 5.5 图表不显示

**问题：** 可视化页面图表不显示

**解决方案：**
1. 检查浏览器控制台是否有错误
2. 确保ECharts库已正确加载
3. 检查图表配置是否正确

---

## 附录：错误码表

| 错误码 | 描述 | HTTP状态码 |
|--------|------|------------|
| AUTH-001 | 用户不存在 | 401 |
| AUTH-002 | 密码错误 | 401 |
| AUTH-003 | Token无效 | 401 |
| AUTH-004 | Token过期 | 401 |
| AUTH-005 | 用户已存在 | 400 |
| PROJ-001 | 项目不存在 | 404 |
| DATA-001 | 数据集不存在 | 404 |
| DATA-002 | 文件类型不支持 | 400 |
| DATA-003 | 文件大小超出限制 | 400 |
| ANAL-001 | 分析不存在 | 404 |
| SYS-001 | 服务器内部错误 | 500 |

---

## 联系方式

如有问题或建议，请联系开发团队：
- 邮箱：support@datamind.example.com
- 文档版本：v1.0.0
- 最后更新：2026年5月