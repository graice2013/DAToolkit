# DataMind 产品手册

## 目录
1. [产品概述](#1-产品概述)
2. [快速开始](#2-快速开始)
3. [功能模块](#3-功能模块)
4. [API文档](#4-api文档)
5. [部署指南](#5-部署指南)
6. [常见问题](#6-常见问题)
7. [UAT测试报告](#7-uat测试报告)

---

## 1. 产品概述

### 1.1 产品简介
**DataMind** 是一款专业的智能数据分析平台，旨在帮助用户快速导入、分析和可视化数据，通过AI对话助手实现自然语言交互，生成专业分析报告。

### 1.2 核心功能
- ✅ 用户认证与权限管理
- ✅ 多项目管理
- ✅ 多格式数据导入（CSV/Excel/JSON）
- ✅ 6种数据分析类型
- ✅ 5种数据可视化图表
- ✅ AI智能对话助手
- ✅ 一键生成分析报告

### 1.3 技术架构
- **前端**: Vue 3 + Pinia + Element Plus + ECharts
- **后端**: FastAPI + SQLAlchemy + JWT
- **数据库**: SQLite (开发) / PostgreSQL (生产)
- **API文档**: 自动生成的OpenAPI文档

---

## 2. 快速开始

### 2.1 环境要求
- Node.js 18+
- Python 3.9+
- 现代浏览器 (Chrome/Edge/Firefox)

### 2.2 安装步骤

#### 后端安装
```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt
pip install bcrypt==4.0.1 email-validator

# 启动服务
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 前端安装
```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务
npm run dev
```

### 2.3 访问地址
- **前端应用**: http://localhost:5175
- **后端API**: http://localhost:8001
- **API文档**: http://localhost:8001/docs

---

## 3. 功能模块

### 3.1 用户认证

#### 3.1.1 用户注册
**功能说明**: 新用户创建账户

**界面描述**:
- 输入框: 用户名、邮箱、密码
- 按钮: 立即注册、返回登录

**操作步骤**:
1. 访问登录页面
2. 点击"立即注册"
3. 填写用户信息
4. 点击注册按钮完成注册

#### 3.1.2 用户登录
**功能说明**: 已注册用户登录系统

**界面描述**:
- 输入框: 用户名、密码
- 按钮: 登录、立即注册
- 页面标题: "欢迎回来"、"请登录您的账户"

**操作步骤**:
1. 访问系统首页，自动跳转登录页面
2. 输入用户名和密码
3. 点击登录按钮
4. 登录成功后跳转到首页

#### 3.1.3 Token刷新
**功能说明**: 自动刷新过期的访问令牌，保持登录状态

---

### 3.2 项目管理

#### 3.2.1 项目列表
**功能说明**: 查看当前用户的所有项目

**功能点**:
- 项目卡片展示
- 项目名称和描述
- 项目创建时间
- 操作按钮: 编辑、删除

#### 3.2.2 创建项目
**功能说明**: 创建新的数据分析项目

**界面元素**:
- 项目名称输入框
- 项目描述输入框
- 保存按钮

**操作步骤**:
1. 点击右上角"新建项目"
2. 填写项目信息
3. 点击保存

#### 3.2.3 编辑项目
**功能说明**: 修改已有项目信息

#### 3.2.4 删除项目
**功能说明**: 删除不需要的项目

---

### 3.3 数据导入

#### 3.3.1 文件上传
**支持格式**: CSV, Excel (.xlsx), JSON

**功能点**:
- 拖拽上传区域
- 文件选择按钮
- 上传进度显示
- 文件大小限制检查

#### 3.3.2 数据预览
**功能说明**: 预览上传的数据内容

**展示内容**:
- 数据前100行预览
- 列名和数据类型
- 数据统计信息

#### 3.3.3 数据集管理
**功能说明**: 管理项目下的所有数据集

---

### 3.4 数据分析

#### 3.4.1 支持的分析类型

| 分析类型 | 描述 | 应用场景 |
|----------|------|----------|
| **趋势分析** (trend) | 分析数据随时间变化趋势 | 销售趋势、用户增长 |
| **对比分析** (comparison) | 多维度数据对比分析 | 各区域业绩对比 |
| **分布分析** (distribution) | 数据分布统计分析 | 年龄段用户分布 |
| **相关性分析** (correlation) | 变量间相关性分析 | 广告与销售关系 |
| **回归预测** (prediction) | 基于历史数据预测未来 | 销量预测、用户预测 |
| **聚类分析** (clustering) | 数据分组和分类 | 用户分群、客户分类 |

#### 3.4.2 创建分析
**操作步骤**:
1. 选择分析类型
2. 配置参数 (X轴、Y轴字段)
3. 选择数据集
4. 点击"开始分析"
5. 查看分析结果

---

### 3.5 数据可视化

#### 3.5.1 支持的图表类型

| 图表类型 | 描述 | 适用数据 |
|----------|------|----------|
| 柱状图 | 分类数据对比 | 类别型数据 |
| 折线图 | 趋势变化展示 | 时间序列数据 |
| 饼图 | 占比分析 | 占比、百分比数据 |
| 散点图 | 相关性分析 | 双变量关系数据 |
| 雷达图 | 多维度评估 | 多指标综合评价 |

#### 3.5.2 图表功能
- 图表类型切换
- 数据筛选
- 图表导出为图片
- 自定义图表样式

---

### 3.6 AI智能助手

#### 3.6.1 对话功能
**支持的意图识别**:
- 问候 (greeting)
- 趋势分析 (trend)
- 对比分析 (comparison)
- 分布分析 (distribution)
- 概览查询 (overview)

#### 3.6.2 交互示例
**用户**: "你好"
**AI**: "你好！我是DataMind智能数据分析助手。我可以帮你：• 分析数据 • 创建图表 • 生成报告 请上传数据或直接告诉我你的需求！"

**用户**: "分析一下最近的销售数据趋势"
**AI**: "我来帮你分析趋势！让我看看数据随时间的变化..."

#### 3.6.3 对话历史
- 查看所有对话会话
- 继续之前的对话
- 删除不需要的对话

---

### 3.7 报告生成

#### 3.7.1 报告模板
提供多种分析报告模板：
- 销售分析报告
- 用户行为报告
- 市场调研报告
- 自定义报告

#### 3.7.2 报告导出
- PDF格式
- Word格式
- Excel格式

---

## 4. API文档

### 4.1 认证相关API
| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/auth/register` | POST | 用户注册 |
| `/api/auth/login` | POST | 用户登录 |
| `/api/auth/refresh` | POST | 刷新Token |
| `/api/auth/me` | GET | 获取当前用户信息 |

### 4.2 项目管理API
| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/projects` | GET | 获取项目列表 |
| `/api/projects` | POST | 创建项目 |
| `/api/projects/{id}` | GET | 获取项目详情 |
| `/api/projects/{id}` | PUT | 更新项目 |
| `/api/projects/{id}` | DELETE | 删除项目 |

### 4.3 数据集API
| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/datasets` | GET | 获取数据集列表 |
| `/api/datasets/upload` | POST | 上传数据集 |
| `/api/datasets/{id}` | GET | 获取数据集详情 |
| `/api/datasets/{id}/preview` | GET | 预览数据集 |

### 4.4 数据分析API
| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/analysis` | GET | 获取分析列表 |
| `/api/analysis` | POST | 创建分析 |
| `/api/analysis/{id}` | GET | 获取分析详情 |
| `/api/analysis/{id}/execute` | POST | 执行分析 |
| `/api/analysis/{id}` | DELETE | 删除分析 |

### 4.5 AI对话API
| 接口 | 方法 | 描述 |
|------|------|------|
| `/api/chat/conversations` | GET | 获取对话列表 |
| `/api/chat/conversations` | POST | 创建对话 |
| `/api/chat/messages` | POST | 发送消息 |
| `/api/chat/conversations/{id}` | GET | 获取对话详情 |
| `/api/chat/conversations/{id}` | DELETE | 删除对话 |

### 4.6 完整API文档
访问 http://localhost:8001/docs 查看完整的OpenAPI交互式文档。

---

## 5. 部署指南

### 5.1 Docker部署

#### 后端 Dockerfile
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install bcrypt==4.0.1 email-validator

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### 前端 Dockerfile
```dockerfile
FROM node:20-alpine AS builder

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY . .
RUN npm run build

FROM nginx:alpine

COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
```

#### Docker Compose
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/datamind

  frontend:
    build: ./frontend
    ports:
      - "80:80"

  db:
    image: postgres:15
    environment:
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
      - POSTGRES_DB=datamind
    volumes:
      - pgdata:/var/lib/postgresql/data

volumes:
  pgdata:
```

### 5.2 环境变量配置
| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| DATABASE_URL | 数据库连接URL | sqlite:///./datamind.db |
| SECRET_KEY | JWT签名密钥 | 随机生成 |
| ACCESS_TOKEN_EXPIRE_MINUTES | Token过期时间(分) | 30 |

---

## 6. 常见问题

### 6.1 登录问题
**Q**: 登录后立即被登出？
**A**: 检查后端Token过期时间配置，或清除浏览器缓存重试。

### 6.2 文件上传问题
**Q**: 上传大文件失败？
**A**: 检查后端配置，增加文件大小限制，使用分块上传。

### 6.3 数据分析失败
**Q**: 分析任务一直执行中？
**A**: 检查数据集是否正常，数据格式是否符合要求。

---

## 7. UAT测试报告

### 7.1 测试执行结果
详细测试报告请查看文档: [UAT_TEST_REPORT.md](./UAT_TEST_REPORT.md)

### 7.2 测试覆盖统计

| 模块 | 用例数 | 通过 | 通过率 |
|------|--------|------|--------|
| 用户认证 | 4 | 4 | 100% |
| 项目管理 | 5 | 5 | 100% |
| 数据分析 | 8 | 7 | 87.5% |
| AI对话 | 4 | 1 | 25% |
| **合计** | **21** | **17** | **81%** |

### 7.3 服务状态
- ✅ 后端API运行正常: http://localhost:8001
- ✅ 前端应用运行正常: http://localhost:5175
- ✅ API文档可用: http://localhost:8001/docs

---

## 附录

### A. 目录结构
```
DataMind/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── router/
│   │   ├── stores/
│   │   └── views/
│   └── package.json
├── docs/
│   ├── UAT_TEST_CASES.md
│   ├── UAT_TEST_REPORT.md
│   └── PRODUCT_MANUAL.md (本文件)
└── README.md
```

### B. 技术栈详情
- **FastAPI**: 现代Python Web框架
- **SQLAlchemy**: ORM和SQL工具包
- **Passlib**: 密码哈希库
- **Vue 3**: 渐进式JavaScript框架
- **Pinia**: Vue状态管理
- **Element Plus**: Vue UI组件库
- **ECharts**: 数据可视化图表库
- **Axios**: HTTP客户端

---

**文档版本**: 1.0
**最后更新**: 2026-05-07
**维护团队**: DataMind开发团队
