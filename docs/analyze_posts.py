import json
import re
from collections import defaultdict

# 读取帖子内容汇总
with open('SOLO挑战赛_数据分析场景_帖子内容汇总.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

posts = data['posts']
print("=" * 80)
print("SOLO挑战赛帖子分析报告")
print("=" * 80)
print(f"\n开始分析 {len(posts)} 条帖子...\n")

# 定义分类关键词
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

problem_keywords = {
    "效率低下": ["效率", "耗时", "手动", "慢", "繁琐", "重复"],
    "数据分散": ["分散", "零散", "多个", "无法集中", "孤岛"],
    "缺乏洞察": ["不知道", "无法判断", "凭感觉", "缺乏数据", "盲目"],
    "门槛太高": ["门槛", "需要", "不会", "不懂", "零基础"],
    "成本过高": ["成本", "贵", "费用", "人力", "投入大"]
}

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

def classify_text(text, keywords_dict):
    """根据关键词分类"""
    if not text:
        return []
    text_lower = text.lower()
    matched = []
    for category, keywords in keywords_dict.items():
        for keyword in keywords:
            if keyword.lower() in text_lower:
                matched.append(category)
                break
    return list(set(matched)) if matched else ["其他"]

def extract_features(post):
    """提取帖子的关键特征"""
    full_content = post.get('full_content', '') or ''
    brief = post.get('brief', '') or ''
    highlights = post.get('highlights', '') or ''
    summary = post.get('summary', '') or ''
    title = post.get('title', '') or ''

    all_text = f"{title} {brief} {highlights} {summary}"

    # 应用场景分类
    scenarios = classify_text(all_text, scenario_keywords)
    if not scenarios or scenarios == ['其他']:
        scenarios = ['通用数据分析']

    # 问题分类
    problems = classify_text(all_text, problem_keywords)
    if not problems or problems == ['其他']:
        problems = ['需求驱动']

    # 算法分类
    algorithms = classify_text(all_text, algorithm_keywords)
    if not algorithms or algorithms == ['其他']:
        algorithms = ['基础数据处理']

    return {
        'scenarios': scenarios,
        'problems': problems,
        'algorithms': algorithms
    }

# 分析所有帖子
analyzed_posts = []
scenario_stats = defaultdict(list)
algorithm_stats = defaultdict(list)
problem_stats = defaultdict(list)

for post in posts:
    features = extract_features(post)

    analyzed_post = {
        'topic_id': post['topic_id'],
        'title': post['title'],
        'author': post['author'],
        'track': post['track'],
        'views': post['views'],
        'votes': post['votes'],
        'scenarios': features['scenarios'],
        'problems': features['problems'],
        'algorithms': features['algorithms'],
        'brief': post['brief'],
        'highlights': post['highlights']
    }
    analyzed_posts.append(analyzed_post)

    # 统计各分类
    for scenario in features['scenarios']:
        scenario_stats[scenario].append(analyzed_post)
    for algorithm in features['algorithms']:
        algorithm_stats[algorithm].append(analyzed_post)
    for problem in features['problems']:
        problem_stats[problem].append(analyzed_post)

print(f"[OK] 分析完成！共分析了 {len(analyzed_posts)} 条帖子\n")

# 保存分析结果
with open('SOLO挑战赛_帖子分析结果.json', 'w', encoding='utf-8') as f:
    json.dump({
        'analyzed_posts': analyzed_posts,
        'scenario_stats': {k: len(v) for k, v in scenario_stats.items()},
        'algorithm_stats': {k: len(v) for k, v in algorithm_stats.items()},
        'problem_stats': {k: len(v) for k, v in problem_stats.items()}
    }, f, ensure_ascii=False, indent=2)

print("\n[STAT] 统计分析结果:\n")
print("应用场景分布:")
for scenario, count in sorted(scenario_stats.items(), key=lambda x: -len(x[1])):
    print(f"  - {scenario}: {len(scenario_stats[scenario])} 个项目")

print("\n算法分类分布:")
for algorithm, count in sorted(algorithm_stats.items(), key=lambda x: -len(x[1])):
    print(f"  - {algorithm}: {len(algorithm_stats[algorithm])} 个项目")

print("\n问题类型分布:")
for problem, count in sorted(problem_stats.items(), key=lambda x: -len(x[1])):
    print(f"  - {problem}: {len(problem_stats[problem])} 个项目")

print("\n[OK] 统计分析结果:\n")
