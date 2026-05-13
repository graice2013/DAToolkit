"""
DataMind API 测试模块

本模块用于对 DataMind 数据分析平台的 REST API 进行端到端测试。
包含用户认证、项目管理、数据分析、AI对话和数据集等功能的测试用例。

使用方法:
    直接运行: python test_api.py
    
环境要求:
    - 后端服务运行在 http://localhost:8001
    - 已安装 requests 库
    - 测试用户 testuser 已存在

作者: DataMind Team
日期: 2026-05-11
"""

import requests
import json

# API 基础地址配置
BASE_URL = "http://localhost:8001/api"


def test_auth():
    """
    测试用户认证功能
    
    功能说明:
        测试用户登录接口，验证用户名和密码，获取访问令牌(Token)
    
    参数:
        无
    
    返回值:
        str: 成功时返回 JWT 访问令牌，失败时返回 None
    """
    print("=" * 50)
    print("测试用户认证")
    print("=" * 50)

    # 发送登录请求，携带用户名和密码
    response = requests.post(f"{BASE_URL}/auth/login", json={
        "username": "testuser",
        "password": "Test123456"
    })
    # 打印登录响应状态码和返回内容
    print(f"登录: {response.status_code} - {response.json()}")

    # 检查登录是否成功：状态码200且success为True
    if response.status_code == 200 and response.json().get("success"):
        # 从响应中提取访问令牌
        token = response.json()["data"]["access_token"]
        # 只打印令牌的前50个字符，保护安全
        print(f"获取Token成功: {token[:50]}...")
        return token
    return None


def test_projects(token):
    """
    测试项目管理功能
    
    功能说明:
        测试项目的创建和列表查询功能
    
    参数:
        token (str): JWT 访问令牌，用于身份验证
    
    返回值:
        int: 成功时返回创建的项目ID，失败时返回 None
    """
    print("\n" + "=" * 50)
    print("测试项目管理")
    print("=" * 50)

    # 设置请求头，包含认证令牌
    headers = {"Authorization": f"Bearer {token}"}

    # 创建新项目
    response = requests.post(f"{BASE_URL}/projects", json={
        "name": "数据分析项目",
        "description": "用于测试数据分析功能"
    }, headers=headers)
    print(f"创建项目: {response.status_code} - {response.json()}")

    # 检查项目创建是否成功
    if response.status_code == 200:
        # 从响应中提取项目ID
        project_id = response.json()["data"]["id"]
        print(f"项目ID: {project_id}")

        # 查询项目列表
        response = requests.get(f"{BASE_URL}/projects", headers=headers)
        print(f"项目列表: {response.status_code} - {response.json()}")

        return project_id
    return None


def test_analysis(token, project_id):
    """
    测试数据分析功能
    
    功能说明:
        测试多种类型的数据分析功能，包括趋势分析、对比分析、
        分布分析、相关性分析、预测分析和聚类分析
    
    参数:
        token (str): JWT 访问令牌，用于身份验证
        project_id (int): 项目ID，指定分析所属的项目
    
    返回值:
        无
    """
    print("\n" + "=" * 50)
    print("测试数据分析")
    print("=" * 50)

    # 设置请求头，包含认证令牌
    headers = {"Authorization": f"Bearer {token}"}

    # 定义所有支持的分析类型
    analysis_types = ["trend", "comparison", "distribution", "correlation", "prediction", "clustering"]

    # 遍历每种分析类型，创建对应的分析任务
    for atype in analysis_types:
        response = requests.post(f"{BASE_URL}/analysis", json={
            "name": f"{atype}分析测试",
            "analysis_type": atype,
            "project_id": project_id,
            "dataset_id": "",  # 空数据集ID，使用默认数据
            "config": {"x_field": "date", "y_field": "sales"}  # 分析配置：X轴为日期，Y轴为销售额
        }, headers=headers)
        # 打印每种分析类型的创建结果
        print(f"创建{atype}分析: {response.status_code} - {response.json().get('message', response.json())}")

    # 查询指定项目的所有分析列表
    response = requests.get(f"{BASE_URL}/analysis?project_id={project_id}", headers=headers)
    print(f"分析列表: {response.status_code} - {response.json()}")


def test_chat(token, project_id):
    """
    测试AI对话功能
    
    功能说明:
        测试与AI助手进行对话的功能，发送消息并获取回复
    
    参数:
        token (str): JWT 访问令牌，用于身份验证
        project_id (int): 项目ID，指定对话上下文所属的项目
    
    返回值:
        无
    """
    print("\n" + "=" * 50)
    print("测试AI对话")
    print("=" * 50)

    # 设置请求头，包含认证令牌
    headers = {"Authorization": f"Bearer {token}"}

    # 发送AI对话消息
    response = requests.post(f"{BASE_URL}/chat/messages", json={
        "content": "分析一下最近的销售数据趋势",  # 用户消息内容
        "conversation_id": None,  # 新建对话，不指定会话ID
        "project_id": project_id  # 关联的项目ID
    }, headers=headers)
    print(f"发送消息: {response.status_code} - {response.json()}")


def test_datasets(token, project_id):
    """
    测试数据集功能
    
    功能说明:
        测试数据集的列表查询功能
    
    参数:
        token (str): JWT 访问令牌，用于身份验证
        project_id (int): 项目ID，用于筛选该项目下的数据集
    
    返回值:
        无
    """
    print("\n" + "=" * 50)
    print("测试数据集")
    print("=" * 50)

    # 设置请求头，包含认证令牌
    headers = {"Authorization": f"Bearer {token}"}

    # 查询指定项目的数据集列表
    response = requests.get(f"{BASE_URL}/datasets?project_id={project_id}", headers=headers)
    print(f"数据集列表: {response.status_code} - {response.json()}")


def run_all_tests():
    """
    运行所有API测试
    
    功能说明:
        按顺序执行所有API测试用例：
        1. 用户认证测试
        2. 项目管理测试
        3. 数据集测试
        4. 数据分析测试
        5. AI对话测试
    
    参数:
        无
    
    返回值:
        无
    """
    print("开始UAT测试...")
    print(f"后端地址: {BASE_URL}")

    # 第一步：测试认证，获取访问令牌
    token = test_auth()
    if not token:
        print("认证失败，退出测试")
        return

    # 第二步：测试项目管理，获取项目ID
    project_id = test_projects(token)
    if not project_id:
        print("创建项目失败，退出测试")
        return

    # 第三步：测试数据集功能
    test_datasets(token, project_id)
    # 第四步：测试数据分析功能
    test_analysis(token, project_id)
    # 第五步：测试AI对话功能
    test_chat(token, project_id)

    # 所有测试完成
    print("\n" + "=" * 50)
    print("所有测试完成!")
    print("=" * 50)


if __name__ == "__main__":
    # 程序入口：当直接运行此文件时执行所有测试
    run_all_tests()
