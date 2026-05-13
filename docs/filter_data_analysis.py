#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SOLO挑战赛帖子内容分析模块

本模块用于分析SOLO挑战赛数据分析场景相关的帖子内容，主要功能包括：
1. 从JSON文件读取帖子数据
2. 基于关键词匹配对帖子进行分类（应用场景、问题类型、算法类型）
3. 统计各类别的分布情况
4. 将分析结果保存到JSON文件

作者: DataMind Team
日期: 2025-05-11
"""

import json
import re
from collections import defaultdict

# ==================== 数据加载部分 ====================

# 读取帖子内容汇总
with open('SOLO挑战赛_数据分析场景_帖子内容汇总.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

posts = data['posts']
print("=" * 80)
print("SOLO挑战赛帖子分析报告")
print("=" * 80)
print(f"\n开始分析 {len(posts)} 条帖子...\n")

# ==================== 关键词定义部分 ====================

# 定义应用场景分类关键词
# 键为分类名称，值为该分类对应的关键词列表
scenario_keywords = {
    "金融数据分析": ["金融", "股票", "A股", "量化", "投资", "ETF", "基金", "信贷", "风控", "交易", "财务"],
    "内容运营分析": ["小红书", "公众号", "B站", "短视频", "抖音", "内容", "运营", "自媒体", "笔记", "文章", "视频"],
    "企业管理分析": ["企业", "管理", "员工", "考勤", "CRM", "ERP", "项目", "团队", "协作", "办公"],
    "教育数据分析": ["教育", "学生", "教师", "课程", "学习", "培训", "教学", "学员"],
    "医疗健康分析": ["医疗", "健康", "医院", "患者", "病历", "诊断"],
    "商业智能分析": ["BI", "商业智能", "数据看板", "报表", "仪表盘", "KPI", "OLAP"],
    "专业领域分析": ["BIM", "工程", "建筑", "施工", "制造", "供应链", "物流"],
    "生活服务分析": ["生活", "服务", "工具", "效率", "个人", "日常"]
}

# 定义问题类型分类关键词
# 用于识别用户在数据分析中遇到的主要痛点
problem_keywords = {
    "效率低下": ["效率", "耗时", "手动", "慢", "繁琐", "重复"],
    "数据分散": ["分散", "零散", "多个", "无法集中", "孤岛"],
    "缺乏洞察": ["不知道", "无法判断", "凭感觉", "缺乏数据", "盲目"],
    "门槛太高": ["门槛", "需要", "不会", "不懂", "零基础"],
    "成本过高": ["成本", "贵", "费用", "人力", "投入大"]
}

# 定义算法/技术分类关键词
# 用于识别帖子中提到的数据处理技术和方法
algorithm_keywords = {
    "数据采集": ["爬虫", "API", "爬取", "采集", "抓取", "OCR", "截图"],
    "数据清洗": ["清洗", "去重", "标准化", "规范化", "格式化"],
    "统计分析": ["统计", "均值", "中位数", "标准差", "IQR", "汇总"],
    "机器学习": ["机器学习", "模型", "预测", "分类", "聚类", "回归", "因子"],
    "自然语言处理": ["NLP", "情感", "文本", "分词", "关键词", "语义"],
    "数据可视化": ["图表", "可视化", "看板", "Dashboard", "ECharts", "matplotlib"],
    "评分模型": ["评分", "评级", "评分模型", "权重", "打分"],
    "优先级模型": ["RICE", "KANO", "优先级", "重要程度"]
}

# ==================== 核心函数定义 ====================

def classify_text(text, keywords_dict):
    """
    根据关键词对文本进行分类

    功能说明:
        遍历关键词字典，检查文本中是否包含任一分类的关键词，
        返回匹配到的所有分类标签

    参数:
        text (str): 待分类的文本内容
        keywords_dict (dict): 关键词字典，格式为 {分类名: [关键词列表]}

    返回值:
        list: 匹配到的分类标签列表，如果没有匹配到任何分类则返回 ["其他"]
    """
    # 处理空文本情况
    if not text:
        return []

    # 将文本转换为小写以实现不区分大小写的匹配
    text_lower = text.lower()
    matched = []

    # 遍历每个分类及其关键词列表
    for category, keywords in keywords_dict.items():
        # 检查当前分类的任一关键词是否在文本中
        for keyword in keywords:
            if keyword.lower() in text_lower:
                # 匹配成功，添加分类标签并跳出内层循环
                matched.append(category)
                break

    # 去重后返回结果，如果没有匹配到则返回 ["其他"]
    return list(set(matched)) if matched else ["其他"]


def extract_features(post):
    """
    提取帖子的关键特征信息

    功能说明:
        从帖子数据中提取标题、简介、亮点、摘要等文本内容，
        并基于关键词匹配分析应用场景、问题类型和算法类型

    参数:
        post (dict): 单个帖子的数据字典，包含以下字段:
            - full_content: 完整内容
            - brief: 简介
            - highlights: 亮点
            - summary: 摘要
            - title: 标题

    返回值:
        dict: 包含以下键的字典:
            - scenarios (list): 应用场景分类列表
            - problems (list): 问题类型分类列表
            - algorithms (list): 算法/技术分类列表
    """
    # 获取帖子的各个文本字段，使用空字符串作为默认值防止None
    full_content = post.get('full_content', '') or ''
    brief = post.get('brief', '') or ''
    highlights = post.get('highlights', '') or ''
    summary = post.get('summary', '') or ''
    title = post.get('title', '') or ''

    # 合并所有文本内容用于综合分析
    all_text = f"{title} {brief} {highlights} {summary}"

    # 应用场景分类
    scenarios = classify_text(all_text, scenario_keywords)
    # 如果没有匹配到具体场景，默认为"通用数据分析"
    if not scenarios or scenarios == ['其他']:
        scenarios = ['通用数据分析']

    # 问题类型分类
    problems = classify_text(all_text, problem_keywords)
    # 如果没有匹配到具体问题，默认为"需求驱动"
    if not problems or problems == ['其他']:
        problems = ['需求驱动']

    # 算法/技术分类
    algorithms = classify_text(all_text, algorithm_keywords)
    # 如果没有匹配到具体算法，默认为"基础数据处理"
    if not algorithms or algorithms == ['其他']:
        algorithms = ['基础数据处理']

    # 返回提取的特征字典
    return {
        'scenarios': scenarios,
        'problems': problems,
        'algorithms': algorithms
    }


# ==================== 主分析流程 ====================

# 初始化分析结果存储列表
analyzed_posts = []

# 使用defaultdict初始化统计字典，自动为不存在的键创建空列表
scenario_stats = defaultdict(list)    # 应用场景统计
algorithm_stats = defaultdict(list)   # 算法类型统计
problem_stats = defaultdict(list)     # 问题类型统计

# 遍历所有帖子进行分析
for post in posts:
    # 提取当前帖子的特征
    features = extract_features(post)

    # 构建分析后的帖子数据结构
    analyzed_post = {
        'topic_id': post['topic_id'],      # 帖子ID
        'title': post['title'],            # 标题
        'author': post['author'],          # 作者
        'track': post['track'],            # 赛道
        'views': post['views'],            # 浏览量
        'votes': post['votes'],            # 投票数
        'scenarios': features['scenarios'],  # 应用场景
        'problems': features['problems'],    # 问题类型
        'algorithms': features['algorithms'], # 算法类型
        'brief': post['brief'],            # 简介
        'highlights': post['highlights']   # 亮点
    }

    # 将分析结果添加到列表
    analyzed_posts.append(analyzed_post)

    # 统计各分类的帖子数量
    # 一个帖子可能属于多个分类，因此需要分别统计
    for scenario in features['scenarios']:
        scenario_stats[scenario].append(analyzed_post)
    for algorithm in features['algorithms']:
        algorithm_stats[algorithm].append(analyzed_post)
    for problem in features['problems']:
        problem_stats[problem].append(analyzed_post)

# 输出分析完成信息
print(f"[OK] 分析完成！共分析了 {len(analyzed_posts)} 条帖子\n")

# ==================== 结果保存部分 ====================

# 将分析结果保存到JSON文件
with open('SOLO挑战赛_帖子分析结果.json', 'w', encoding='utf-8') as f:
    json.dump({
        'analyzed_posts': analyzed_posts,  # 详细分析结果
        'scenario_stats': {k: len(v) for k, v in scenario_stats.items()},   # 场景统计
        'algorithm_stats': {k: len(v) for k, v in algorithm_stats.items()}, # 算法统计
        'problem_stats': {k: len(v) for k, v in problem_stats.items()}      # 问题统计
    }, f, ensure_ascii=False, indent=2)  # 确保中文字符正常显示，使用2空格缩进

# ==================== 统计报告输出 ====================

print("\n[STAT] 统计分析结果:\n")

# 输出应用场景分布统计
print("应用场景分布:")
# 按帖子数量降序排序
for scenario, count in sorted(scenario_stats.items(), key=lambda x: -len(x[1])):
    print(f"  - {scenario}: {len(scenario_stats[scenario])} 个项目")

# 输出算法分类分布统计
print("\n算法分类分布:")
for algorithm, count in sorted(algorithm_stats.items(), key=lambda x: -len(x[1])):
    print(f"  - {algorithm}: {len(algorithm_stats[algorithm])} 个项目")

# 输出问题类型分布统计
print("\n问题类型分布:")
for problem, count in sorted(problem_stats.items(), key=lambda x: -len(x[1])):
    print(f"  - {problem}: {len(problem_stats[problem])} 个项目")

print("\n[OK] 统计分析结果已保存到 SOLO挑战赛_帖子分析结果.json")
