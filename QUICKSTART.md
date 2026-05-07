# DataMind 快速启动指南

## 5分钟快速启动

### 步骤 1：启动后端

```bash
cd backend

# Windows
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env

# 初始化数据库（包含演示数据）
python scripts/init_db.py

# 启动
uvicorn app.main:app --reload
```

### 步骤 2：启动前端

打开新的终端窗口：

```bash
cd docs/frontend

# 用浏览器直接打开 index.html 文件
```

### 步骤 3：开始使用

1. 打开浏览器访问前端
2. 点击页面中的登录入口，或直接使用演示功能
3. 演示账号：demo / demo123
4. 上传数据文件（CSV/Excel格式）
5. 选择分析类型，开始分析！

## 功能演示流程

### 传统分析模式

1. 创建项目
2. 上传数据文件（销售数据示例）
3. 选择分析类型（趋势/对比/分布等）
4. 查看可视化图表
5. 导出分析报告

### AI对话模式

1. 进入AI助手页面
2. 用自然语言提问："帮我分析一下销售趋势"
3. 系统自动识别意图并执行分析
4. 查看智能分析结果

## 支持的文件格式

- CSV (.csv)
- Excel (.xlsx, .xls)

## 分析功能列表

| 分析类型 | 说明 |
|---------|------|
| 趋势分析 | 时间序列变化趋势 |
| 对比分析 | 多维度对比分析 |
| 分布分析 | 数据分布特征 |
| 相关性分析 | 变量间相关性 |
| 回归预测 | 预测未来值 |
| 聚类分析 | 数据分组 |

## 常见问题

**Q: 后端启动失败？**

A: 确保Python版本 >= 3.8，所有依赖已安装。

**Q: 上传文件没反应？**

A: 检查文件大小和格式，确保后端服务正常运行。

**Q: 如何重置演示数据？**

A: 删除 backend/data/datamind.db，重新运行 python scripts/init_db.py

## 技术支持

参考 docs/DEPLOYMENT.md 获取详细部署文档。
