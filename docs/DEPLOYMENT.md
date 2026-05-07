# DataMind 部署指南

## 快速开始

### 开发环境启动

#### 1. 后端启动

```bash
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt

# 复制环境配置
copy .env.example .env

# 初始化数据库和模拟数据
python scripts/init_db.py

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

后端API将在 http://localhost:8000 运行

API文档地址：http://localhost:8000/docs

#### 2. 前端启动

```bash
cd docs/frontend

npm install

npm run dev
```

然后在浏览器访问 http://localhost:3000

## Docker 部署

### 开发环境

```bash
cd backend

# 构建镜像并启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

### 生产环境

```bash
# 复制并配置环境变量
cp .env.example .env
# 编辑 .env 文件，设置 SECRET_KEY、DOCKERHUB_USERNAME 等

# 使用生产配置启动
docker-compose -f docker-compose.prod.yml up -d
```

## 自动部署（GitHub Actions）

### 配置步骤

1. **在 GitHub 仓库设置 Secrets**：
   - `DOCKERHUB_USERNAME` - Docker Hub 用户名
   - `DOCKERHUB_TOKEN` - Docker Hub 访问令牌
   - `SERVER_HOST` - 服务器 IP 地址
   - `SERVER_USERNAME` - 服务器用户名
   - `SERVER_PASSWORD` - 服务器密码
   - `SERVER_PORT` - SSH 端口（默认 22）

2. **服务器端准备**：
   ```bash
   # 在服务器上安装 Docker 和 Docker Compose
   sudo apt update
   sudo apt install docker.io docker-compose -y
   
   # 创建项目目录
   mkdir -p /opt/datamind
   cd /opt/datamind
   
   # 复制 docker-compose.prod.yml 和 .env 文件到服务器
   ```

3. **触发部署**：
   - 推送代码到 `main` 分支即可自动触发部署流程

### 工作流说明

GitHub Actions 工作流包含以下步骤：
1. 拉取代码
2. 构建后端 Docker 镜像并推送到 Docker Hub
3. 构建前端 Docker 镜像并推送到 Docker Hub
4. 通过 SSH 连接服务器，拉取最新镜像并重启服务

## 使用部署脚本

```bash
# 启动开发环境
./deploy.sh dev

# 启动生产环境
./deploy.sh prod
```

## 测试账号

系统自动创建的演示账号：

- 用户名：`demo`
- 密码：`demo123`

## 环境变量配置

参考 `.env.example` 文件：

```env
APP_NAME=DataMind
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
DATABASE_URL=sqlite:///./data/datamind.db
UPLOAD_DIR=./uploads
```

## 功能模块

### 1. 用户认证
- 用户注册
- 用户登录
- JWT Token认证
- Token刷新

### 2. 项目管理
- 创建项目
- 查看项目列表
- 编辑项目
- 删除项目

### 3. 数据管理
- CSV/Excel文件上传
- 数据预览
- 数据元信息自动提取

### 4. 数据分析
- 趋势分析
- 对比分析
- 分布分析
- 相关性分析
- 回归预测
- 聚类分析

### 5. AI对话助手
- 自然语言交互
- 意图识别
- 自动分析

### 6. 报告导出
- CSV导出
- 分析摘要生成

## 数据初始化脚本

```bash
# 生成模拟销售数据
python scripts/generate_sales_data.py

# 初始化数据库和演示数据
python scripts/init_db.py
```

## 项目结构

```
DAToolkit/
├── .github/workflows/
│   └── deploy.yml          # GitHub Actions 部署工作流
├── backend/
│   ├── app/               # API路由
│   │   ├── api/           # 核心功能（安全、缓存）
│   │   ├── core/          # 数据模型
│   │   ├── models/        # Pydantic模式
│   │   ├── schemas/       # 业务逻辑
│   │   └── services/      # 工具脚本
│   ├── scripts/           # 依赖文件
│   ├── requirements.txt   # Docker配置
│   ├── Dockerfile         # 容器编排
│   └── docker-compose.yml
├── docs/
│   └── frontend/          # 前端代码
│       ├── Dockerfile     # 前端Docker配置
│       └── nginx.conf     # Nginx配置
├── docker-compose.prod.yml # 生产环境配置
├── deploy.sh              # 一键部署脚本
└── .env.example           # 环境变量示例
```

## API使用示例

### 登录
```javascript
POST /api/auth/login
{
  "username": "demo",
  "password": "demo123"
}
```

### 获取项目列表
```javascript
GET /api/projects
Authorization: Bearer <token>
```

### 上传数据
```javascript
POST /api/datasets/upload
Authorization: Bearer <token>
Content-Type: multipart/form-data
```

### 创建分析
```javascript
POST /api/analysis
Authorization: Bearer <token>
{
  "name": "销售趋势",
  "project_id": "...",
  "analysis_type": "trend",
  "config": {}
}
```

## 性能优化

1. **缓存机制**：API响应缓存（5分钟TTL）
2. **限流保护**：IP限流（100次/分钟）
3. **后台任务**：分析任务异步执行
4. **数据库索引**：关键字段索引优化

## 生产环境建议

1. 使用PostgreSQL替代SQLite
2. 配置Redis用于缓存和会话
3. 使用Gunicorn + Nginx部署
4. 配置HTTPS（推荐使用Let's Encrypt）
5. 设置日志和监控
6. 配置文件备份策略
7. 使用反向代理（如Nginx）处理SSL和负载均衡
