"""
服务层模块（Services Package）

本模块是 DataMind 智能数据分析平台的服务层，封装了所有业务逻辑。
服务层位于路由层（API）和数据层（Models/Database）之间，负责：
    - 用户管理（认证、注册、信息更新等）
    - 项目管理（创建、更新、删除项目等）
    - 数据集管理（上传、存储、元数据维护等）
    - 数据分析（趋势分析、回归分析、聚类分析、机器学习等）
    - 报告生成（CSV、Excel、文本摘要等格式的报告导出）
    - 智能对话（对话管理、意图识别、响应生成等）
    - 数据预处理（缺失值处理、异常值检测、编码、缩放、特征工程等）
    - 数据准备（清洗、转换、聚合、指标定义等）

使用方式：
    from app.services.user_service import UserService
    from app.services.project_service import ProjectService
    ...
"""
