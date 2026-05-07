import requests
import json

BASE_URL = "http://localhost:8001/api"

def test_auth():
    print("=" * 50)
    print("测试用户认证")
    print("=" * 50)

    # Login
    response = requests.post(f"{BASE_URL}/auth/login", json={
        "username": "testuser",
        "password": "Test123456"
    })
    print(f"登录: {response.status_code} - {response.json()}")

    if response.status_code == 200 and response.json().get("success"):
        token = response.json()["data"]["access_token"]
        print(f"获取Token成功: {token[:50]}...")
        return token
    return None

def test_projects(token):
    print("\n" + "=" * 50)
    print("测试项目管理")
    print("=" * 50)

    headers = {"Authorization": f"Bearer {token}"}

    # Create project
    response = requests.post(f"{BASE_URL}/projects", json={
        "name": "数据分析项目",
        "description": "用于测试数据分析功能"
    }, headers=headers)
    print(f"创建项目: {response.status_code} - {response.json()}")

    if response.status_code == 200:
        project_id = response.json()["data"]["id"]
        print(f"项目ID: {project_id}")

        # List projects
        response = requests.get(f"{BASE_URL}/projects", headers=headers)
        print(f"项目列表: {response.status_code} - {response.json()}")

        return project_id
    return None

def test_analysis(token, project_id):
    print("\n" + "=" * 50)
    print("测试数据分析")
    print("=" * 50)

    headers = {"Authorization": f"Bearer {token}"}

    analysis_types = ["trend", "comparison", "distribution", "correlation", "prediction", "clustering"]

    for atype in analysis_types:
        response = requests.post(f"{BASE_URL}/analysis", json={
            "name": f"{atype}分析测试",
            "analysis_type": atype,
            "project_id": project_id,
            "dataset_id": "",
            "config": {"x_field": "date", "y_field": "sales"}
        }, headers=headers)
        print(f"创建{atype}分析: {response.status_code} - {response.json().get('message', response.json())}")

    # List analyses
    response = requests.get(f"{BASE_URL}/analysis?project_id={project_id}", headers=headers)
    print(f"分析列表: {response.status_code} - {response.json()}")

def test_chat(token, project_id):
    print("\n" + "=" * 50)
    print("测试AI对话")
    print("=" * 50)

    headers = {"Authorization": f"Bearer {token}"}

    # Send message
    response = requests.post(f"{BASE_URL}/chat/messages", json={
        "content": "分析一下最近的销售数据趋势",
        "conversation_id": None,
        "project_id": project_id
    }, headers=headers)
    print(f"发送消息: {response.status_code} - {response.json()}")

def test_datasets(token, project_id):
    print("\n" + "=" * 50)
    print("测试数据集")
    print("=" * 50)

    headers = {"Authorization": f"Bearer {token}"}

    # List datasets
    response = requests.get(f"{BASE_URL}/datasets?project_id={project_id}", headers=headers)
    print(f"数据集列表: {response.status_code} - {response.json()}")

def run_all_tests():
    print("开始UAT测试...")
    print(f"后端地址: {BASE_URL}")

    token = test_auth()
    if not token:
        print("认证失败，退出测试")
        return

    project_id = test_projects(token)
    if not project_id:
        print("创建项目失败，退出测试")
        return

    test_datasets(token, project_id)
    test_analysis(token, project_id)
    test_chat(token, project_id)

    print("\n" + "=" * 50)
    print("所有测试完成!")
    print("=" * 50)

if __name__ == "__main__":
    run_all_tests()