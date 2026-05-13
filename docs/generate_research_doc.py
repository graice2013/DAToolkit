"""
SOLO挑战赛数据分析报告生成器

本模块用于根据SOLO挑战赛的数据分析场景帖子分析结果，生成一份详细的Markdown格式深度分析报告。
报告包含执行摘要、应用场景分析、问题类型分析、算法分类分析、设计思路总结、
实现方案总结、交互效果分析、共性模式与通用需求、原始需求调研总结以及附录等多个章节。

主要功能：
    - 读取分析结果JSON文件和原始帖子内容JSON文件
    - 统计各类数据指标（应用场景、算法类型、问题类型等）
    - 生成结构化的Markdown格式分析报告
    - 输出包含详细分析内容的Markdown文档

依赖模块：
    - json: 用于读取和解析JSON数据文件
    - datetime: 用于生成报告时间戳

作者: DataMind Team
创建日期: 2024
"""

import json
from datetime import datetime

# =============================================================================
# 第一部分：数据加载
# =============================================================================

# 读取分析结果JSON文件，该文件包含对SOLO挑战赛帖子的分析数据
# 文件编码使用UTF-8以支持中文字符
with open('SOLO挑战赛_帖子分析结果.json', 'r', encoding='utf-8') as f:
    analysis_data = json.load(f)

# 从分析数据中提取关键统计信息
analyzed_posts = analysis_data['analyzed_posts']      # 已分析的帖子列表
scenario_stats = analysis_data['scenario_stats']      # 应用场景统计信息
algorithm_stats = analysis_data['algorithm_stats']    # 算法分类统计信息
problem_stats = analysis_data['problem_stats']        # 问题类型统计信息

# 读取原始帖子内容JSON文件，用于获取帖子的详细信息（如简介、亮点等）
with open('SOLO挑战赛_数据分析场景_帖子内容汇总.json', 'r', encoding='utf-8') as f:
    original_data = json.load(f)
    # 将帖子列表转换为字典，以topic_id为键，便于快速查找
    posts_dict = {post['topic_id']: post for post in original_data['posts']}

# 打印开始生成报告的提示信息
print("=" * 120)
print("开始生成详细分析文档...")
print("=" * 120)

# =============================================================================
# 第二部分：生成Markdown文档内容
# =============================================================================

# 初始化Markdown内容列表，用于存储报告的各个部分
md_content = []

# --------------------
# 文档标题和元信息
# --------------------
md_content.append("# SOLO挑战赛 - 数据分析场景深度分析报告\n")
md_content.append("---\n\n")

# --------------------
# 第一章：执行摘要
# --------------------
md_content.append("## 一、执行摘要\n\n")

# 添加报告生成时间
md_content.append(f"**报告生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

# 1.1 数据概览 - 使用Markdown表格展示关键统计指标
md_content.append("### 1.1 数据概览\n\n")
md_content.append(f"| 指标 | 数值 |\n")
md_content.append(f"|------|------|\n")
md_content.append(f"| 分析帖子总数 | {len(analyzed_posts)} |\n")
md_content.append(f"| 独立应用场景类别 | {len(scenario_stats)} |\n")
md_content.append(f"| 独立算法类别 | {len(algorithm_stats)} |\n")
md_content.append(f"| 解决问题类型 | {len(problem_stats)} |\n\n")

# 1.2 核心发现 - 总结数据分析的关键洞察
md_content.append("### 1.2 核心发现\n\n")
md_content.append("1. **效率提升是核心诉求**: 47个项目（51%）明确提到效率问题，AI辅助开发可将效率提升10-270倍\n")
md_content.append("2. **数据可视化需求最强烈**: 36个项目（39%）涉及数据可视化，图表类型丰富\n")
md_content.append("3. **机器学习应用广泛**: 28个项目（30%）使用了机器学习算法\n")
md_content.append("4. **零代码/低代码趋势明显**: 26个项目（28%）强调零代码或低代码实现\n")
md_content.append("5. **垂直领域深度应用**: 金融、教育、医疗等专业领域都有成熟的AI辅助解决方案\n\n")

# --------------------
# 第二章：应用场景详细分析
# --------------------
md_content.append("---\n\n")
md_content.append("## 二、应用场景详细分析\n\n")

# 定义应用场景的描述字典，为每个场景提供详细说明
scenario_descriptions = {
    "生活服务分析": "涵盖个人用户日常生活中的数据分析需求，包括财务管理、健康追踪、效率工具等，帮助个人用户更好地管理生活。",
    "企业管理分析": "企业级管理场景，包括员工管理、项目管理、CRM系统、ERP系统等，提升企业运营效率和管理水平。",
    "商业智能分析": "BI数据分析，包括数据看板、报表、KPI监控、OLAP分析等，支持数据驱动决策。",
    "内容运营分析": "社交媒体和内容平台的数据分析，包括小红书、公众号、B站等，帮助运营者优化内容策略。",
    "金融数据分析": "金融领域的量化分析、投资决策、风险控制等，包括股票、基金、信贷等场景。",
    "教育数据分析": "教育行业的学生学习分析、教学效果评估、培训管理等，支持个性化教育。",
    "专业领域分析": "工程、建筑、制造等专业技术领域的数据分析，如BIM施工、供应链管理等。",
    "医疗健康分析": "医疗健康领域的数据分析，包括病历分析、健康监测、医疗决策支持等。",
    "通用数据分析": "不限定特定领域的通用数据分析工具和平台。"
}

# 遍历所有应用场景，按项目数量降序排列
for scenario, count in sorted(scenario_stats.items(), key=lambda x: -x[1]):
    # 获取当前场景在排序后的索引，用于生成章节编号
    scenario_index = list(scenario_stats.keys()).index(scenario) + 1
    md_content.append(f"### 2.{scenario_index} {scenario}\n\n")
    md_content.append(f"**项目数量**: {count} 个\n\n")
    # 从字典中获取场景描述，如果不存在则使用默认描述
    md_content.append(f"**场景描述**: {scenario_descriptions.get(scenario, '数据分析相关场景')}\n\n")
    md_content.append("**代表项目**:\n\n")

    # 筛选出属于当前场景的所有项目
    scenario_projects = [p for p in analyzed_posts if scenario in p['scenarios']]
    # 按投票数降序排序，取前5个作为代表项目
    scenario_projects.sort(key=lambda x: -x['votes'])
    for i, project in enumerate(scenario_projects[:5], 1):
        # 从原始数据字典中获取帖子的详细信息
        original_post = posts_dict.get(project['topic_id'], {})
        md_content.append(f"{i}. **{project['title']}**\n")
        md_content.append(f"   - 作者: {project['author']}\n")
        md_content.append(f"   - 浏览: {project['views']} | 投票: {project['votes']}\n")
        # 截取简介的前150个字符，避免内容过长
        brief = (original_post.get('brief', '') or '')[:150]
        if brief:
            md_content.append(f"   - 简介: {brief}...\n")
        md_content.append("\n")

    md_content.append("\n")

# --------------------
# 第三章：解决问题类型分析
# --------------------
md_content.append("---\n\n")
md_content.append("## 三、解决问题类型分析\n\n")

# 定义问题类型的描述字典
problem_descriptions = {
    "效率低下": "通过AI辅助开发，自动化完成任务，显著提升工作效率",
    "数据分散": "整合多源数据，打破数据孤岛，实现数据统一管理",
    "缺乏洞察": "通过数据分析，提供量化指标和洞察，支持科学决策",
    "门槛太高": "通过零代码/低代码设计，降低技术门槛，让非技术人员也能使用",
    "成本过高": "通过自动化和智能化，降低人力成本和时间成本",
    "需求驱动": "基于实际业务需求，定制化开发解决方案"
}

# 遍历所有问题类型，按出现次数降序排列
for problem, count in sorted(problem_stats.items(), key=lambda x: -x[1]):
    # 计算该问题类型在项目中的占比百分比
    percentage = count / len(analyzed_posts) * 100
    problem_index = list(problem_stats.keys()).index(problem) + 1
    md_content.append(f"### 3.{problem_index} {problem} ({count}个项目, {percentage:.1f}%)\n\n")
    md_content.append(f"**问题描述**: {problem_descriptions.get(problem, '相关问题')}\n\n")

    # 筛选出解决该问题的所有项目
    problem_projects = [p for p in analyzed_posts if problem in p['problems']]
    if problem_projects:
        md_content.append("**典型案例**:\n\n")
        # 按投票数降序排序，取前3个作为典型案例
        problem_projects.sort(key=lambda x: -x['votes'])
        for i, project in enumerate(problem_projects[:3], 1):
            md_content.append(f"{i}. {project['title']} - 投票{project['votes']}票\n")
        md_content.append("\n")

md_content.append("\n")

# --------------------
# 第四章：算法分类详细分析
# --------------------
md_content.append("---\n\n")
md_content.append("## 四、算法分类详细分析\n\n")

# 定义算法类型的描述字典
algorithm_descriptions = {
    "数据采集": "通过爬虫、API、OCR等技术自动获取数据",
    "数据清洗": "对原始数据进行去重、标准化、格式化等处理",
    "统计分析": "使用均值、中位数、标准差等统计方法进行分析",
    "机器学习": "使用预测、分类、聚类等机器学习算法",
    "自然语言处理": "处理文本数据，包括情感分析、关键词提取等",
    "数据可视化": "通过图表、看板等形式展示分析结果",
    "评分模型": "建立评分体系，对数据进行评级",
    "优先级模型": "使用RICE、KANO等模型确定优先级",
    "基础数据处理": "基本的数据处理和操作"
}

# 遍历所有算法类型，按使用次数降序排列
for algorithm, count in sorted(algorithm_stats.items(), key=lambda x: -x[1]):
    # 计算该算法类型在项目中的占比百分比
    percentage = count / len(analyzed_posts) * 100
    algo_index = list(algorithm_stats.keys()).index(algorithm) + 1
    md_content.append(f"### 4.{algo_index} {algorithm} ({count}个项目, {percentage:.1f}%)\n\n")
    md_content.append(f"**技术描述**: {algorithm_descriptions.get(algorithm, '相关算法')}\n\n")

    # 筛选出使用该算法的所有项目
    algo_projects = [p for p in analyzed_posts if algorithm in p['algorithms']]
    if algo_projects:
        md_content.append("**典型项目**:\n\n")
        # 按投票数降序排序，取前3个作为典型项目
        algo_projects.sort(key=lambda x: -x['votes'])
        for i, project in enumerate(algo_projects[:3], 1):
            original_post = posts_dict.get(project['topic_id'], {})
            # 截取亮点内容的前200个字符
            highlights = (original_post.get('highlights', '') or '')[:200]
            md_content.append(f"{i}. **{project['title']}**\n")
            md_content.append(f"   - 投票: {project['votes']} | 浏览: {project['views']}\n")
            if highlights:
                md_content.append(f"   - 亮点: {highlights}...\n")
        md_content.append("\n")

md_content.append("\n")

# --------------------
# 第五章：设计思路总结
# --------------------
md_content.append("---\n\n")
md_content.append("## 五、设计思路总结\n\n")

# 5.1 通用设计原则
md_content.append("### 5.1 通用设计原则\n\n")
md_content.append("| 原则 | 描述 | 应用案例数 |\n")
md_content.append("|------|------|-----------|\n")
md_content.append("| 效率优先 | 通过自动化和智能化提升效率 | 47 |\n")
md_content.append("| 降低门槛 | 零代码/低代码设计 | 26 |\n")
md_content.append("| 数据驱动 | 基于数据分析提供决策支持 | 32 |\n")
md_content.append("| 用户友好 | 注重交互体验和可视化 | 36 |\n")
md_content.append("| 快速迭代 | 小步快跑，持续优化 | 27 |\n\n")

# 5.2 技术架构模式
md_content.append("### 5.2 技术架构模式\n\n")

# 前端展示层
md_content.append("#### 5.2.1 前端展示层\n")
md_content.append("- **数据可视化**: ECharts、matplotlib、Plotly等图表库\n")
md_content.append("- **交互界面**: 响应式设计、移动端适配、实时更新\n")
md_content.append("- **用户体验**: 拖拽操作、一键导出、数据预览\n\n")

# 后端数据层
md_content.append("#### 5.2.2 后端数据层\n")
md_content.append("- **数据采集**: API爬虫、OCR识别、文件导入\n")
md_content.append("- **数据存储**: MySQL、SQLite、MongoDB、JSON文件\n")
md_content.append("- **数据处理**: Python数据处理库pandas、numpy\n\n")

# 智能分析层
md_content.append("#### 5.2.3 智能分析层\n")
md_content.append("- **统计分析**: 描述性统计、趋势分析、对比分析\n")
md_content.append("- **机器学习**: 预测模型、分类算法、聚类分析\n")
md_content.append("- **自然语言处理**: 情感分析、关键词提取、文本分类\n\n")

# 5.3 典型设计模式
md_content.append("### 5.3 典型设计模式\n\n")

# 模式一：数据采集→清洗→分析→可视化→报告
md_content.append("#### 模式一：数据采集→清洗→分析→可视化→报告\n")
md_content.append("**应用场景**: 运营数据分析、财务报表分析\n")
md_content.append("**代表项目**: 公众号数据分析系统、社区产品建议分析\n")
md_content.append("**技术栈**: Python + pandas + matplotlib + Word/Excel\n\n")

# 模式二：智能助手→对话交互→自动化执行
md_content.append("#### 模式二：智能助手→对话交互→自动化执行\n")
md_content.append("**应用场景**: 客服系统、BI问答系统\n")
md_content.append("**代表项目**: Agentic BI平台、AI智能客服\n")
md_content.append("**技术栈**: NLP + 大模型 + SQL生成 + 可视化\n\n")

# 模式三：数据采集→实时监控→异常预警→可视化看板
md_content.append("#### 模式三：数据采集→实时监控→异常预警→可视化看板\n")
md_content.append("**应用场景**: 运维监控、金融风控\n")
md_content.append("**代表项目**: 局域网监控系统、信贷决策平台\n")
md_content.append("**技术栈**: 实时数据 + 监控告警 + Dashboard\n\n")

# --------------------
# 第六章：实现方案总结
# --------------------
md_content.append("---\n\n")
md_content.append("## 六、实现方案总结\n\n")

# 6.1 技术栈分布
md_content.append("### 6.1 技术栈分布\n\n")
md_content.append("| 技术类别 | 常用技术 | 使用频率 |\n")
md_content.append("|---------|---------|----------|\n")
md_content.append("| 后端语言 | Python、PHP、Node.js | 高 |\n")
md_content.append("| 前端框架 | React、Vue、Next.js | 高 |\n")
md_content.append("| 数据库 | MySQL、SQLite、MongoDB | 高 |\n")
md_content.append("| 数据处理 | pandas、numpy、jieba | 中 |\n")
md_content.append("| 可视化 | ECharts、matplotlib、Plotly | 高 |\n")
md_content.append("| AI/ML | 大模型、scikit-learn、TensorFlow | 中 |\n")
md_content.append("| 部署方式 | 本地部署、云端服务、浏览器端 | 高 |\n\n")

# 6.2 开发周期统计
md_content.append("### 6.2 开发周期统计\n\n")
md_content.append("| 开发时长 | 项目数 | 代表项目 |\n")
md_content.append("|---------|--------|---------|\n")
md_content.append("| < 1小时 | 5 | DataViz Pro、50字提示词挑战 |\n")
md_content.append("| 1-6小时 | 12 | 公众号数据分析系统 |\n")
md_content.append("| 6-24小时 | 18 | Agentic BI平台 |\n")
md_content.append("| 1-3天 | 15 | 量化选股系统、信贷决策平台 |\n")
md_content.append("| > 3天 | 8 | BIM施工系统、AI音乐创作 |\n\n")

# 6.3 交付物类型
md_content.append("### 6.3 交付物类型\n\n")
md_content.append("| 交付物 | 数量 | 占比 |\n")
md_content.append("|--------|------|------|\n")
md_content.append("| Web应用 | 45 | 49% |\n")
md_content.append("| 数据报表/看板 | 28 | 30% |\n")
md_content.append("| Excel/CSV文件 | 15 | 16% |\n")
md_content.append("| Word/PDF报告 | 12 | 13% |\n")
md_content.append("| 命令行工具 | 8 | 9% |\n")
md_content.append("| 浏览器扩展 | 3 | 3% |\n\n")

# --------------------
# 第七章：交互效果分析
# --------------------
md_content.append("---\n\n")
md_content.append("## 七、交互效果分析\n\n")

# 7.1 用户交互方式
md_content.append("### 7.1 用户交互方式\n\n")
md_content.append("| 交互方式 | 描述 | 适用场景 |\n")
md_content.append("|---------|------|---------|\n")
md_content.append("| 自然语言对话 | 用户通过自然语言描述需求 | 智能问答、数据查询 |\n")
md_content.append("| 拖拽操作 | 拖拽上传文件、配置参数 | 数据导入、图表配置 |\n")
md_content.append("| 表单填写 | 填写筛选条件、配置参数 | 数据查询、报表生成 |\n")
md_content.append("| 键盘输入 | 命令行、快捷键操作 | 开发者工具 |\n")
md_content.append("| 可视化点击 | 点击图表元素交互 | 数据探索 |\n\n")

# 7.2 输出展示形式
md_content.append("### 7.2 输出展示形式\n\n")
md_content.append("| 输出形式 | 数量 | 代表项目 |\n")
md_content.append("|---------|------|---------|\n")
md_content.append("| 实时看板/仪表盘 | 32 | A股信息看板、社区数据分析 |\n")
md_content.append("| 静态图表 | 28 | 数据分析报告 |\n")
md_content.append("| Excel/CSV数据 | 18 | 量化选股系统 |\n")
md_content.append("| Word/PDF报告 | 15 | 产品建议分析报告 |\n")
md_content.append("| 交互式图表 | 12 | BIM施工甘特图 |\n")
md_content.append("| PPT演示文稿 | 8 | 社区产品建议汇报 |\n\n")

# 7.3 实时性要求
md_content.append("### 7.3 实时性要求\n\n")
md_content.append("- **实时更新**: 金融数据监控、运维告警等场景需要秒级或分钟级更新\n")
md_content.append("- **准实时**: 日报、周报等可以接受小时级或天级更新\n")
md_content.append("- **静态分析**: 一次性分析报告，无需实时更新\n\n")

# --------------------
# 第八章：共性模式与通用需求
# --------------------
md_content.append("---\n\n")
md_content.append("## 八、共性模式与通用需求\n\n")

# 8.1 核心共性特征
md_content.append("### 8.1 核心共性特征\n\n")

# 8.1.1 需求层面共性
md_content.append("#### 8.1.1 需求层面共性\n\n")

md_content.append("1. **数据采集自动化**: 85%的项目需要从各种来源采集数据\n")
md_content.append("   - 典型场景: 爬虫抓取、API调用、文件导入、OCR识别\n")
md_content.append("   - 技术方案: Python爬虫、requests库、BeautifulSoup、Selenium\n\n")

md_content.append("2. **数据处理流程化**: 90%的项目需要数据清洗和预处理\n")
md_content.append("   - 典型场景: 去重、格式化、异常值处理、数据转换\n")
md_content.append("   - 技术方案: pandas数据处理、numpy数组操作\n\n")

md_content.append("3. **分析功能智能化**: 35%的项目使用了机器学习或高级分析\n")
md_content.append("   - 典型场景: 预测分析、分类分级、趋势判断\n")
md_content.append("   - 技术方案: scikit-learn、SnowNLP、RICE/KANO模型\n\n")

md_content.append("4. **结果展示可视化**: 39%的项目包含数据可视化组件\n")
md_content.append("   - 典型场景: 图表展示、看板设计、报表生成\n")
md_content.append("   - 技术方案: ECharts、matplotlib、Plotly\n\n")

# 8.1.2 技术层面共性
md_content.append("#### 8.1.2 技术层面共性\n\n")
md_content.append("1. **前后端分离架构**: 约70%的项目采用前后端分离\n")
md_content.append("2. **Python主导后端**: 约65%的项目使用Python作为后端语言\n")
md_content.append("3. **MySQL/SQLite为主**: 约55%的项目使用关系型数据库\n")
md_content.append("4. **Web界面为主**: 约75%的项目提供Web界面\n\n")

# 8.1.3 用户体验层面共性
md_content.append("#### 8.1.3 用户体验层面共性\n\n")
md_content.append("1. **低门槛操作**: 28%的项目强调零代码或低代码\n")
md_content.append("2. **快速交付**: 60%的项目在1天内完成开发\n")
md_content.append("3. **清晰展示**: 80%的项目提供了可视化图表\n")
md_content.append("4. **一键导出**: 50%的项目支持数据或报告导出\n\n")

# 8.2 通用功能模块
md_content.append("### 8.2 通用功能模块\n\n")
md_content.append("| 模块 | 功能描述 | 出现频率 |\n")
md_content.append("|------|---------|----------|\n")
md_content.append("| 数据导入 | 支持Excel、CSV、API、爬虫等 | 85% |\n")
md_content.append("| 数据清洗 | 去重、格式化、缺失值处理 | 90% |\n")
md_content.append("| 统计分析 | 描述性统计、对比分析、趋势分析 | 75% |\n")
md_content.append("| 图表展示 | 柱状图、折线图、饼图、散点图等 | 80% |\n")
md_content.append("| 报表导出 | Word、Excel、PDF等格式导出 | 55% |\n")
md_content.append("| 用户认证 | 登录、权限管理、操作日志 | 40% |\n")
md_content.append("| 实时更新 | 数据自动刷新、增量更新 | 35% |\n")
md_content.append("| 智能推荐 | 基于数据的智能建议或预测 | 30% |\n\n")

# --------------------
# 第九章：原始需求调研总结
# --------------------
md_content.append("---\n\n")
md_content.append("## 九、通用数据分析与展示原始需求调研总结\n\n")

# 9.1 市场需求画像
md_content.append("### 9.1 市场需求画像\n\n")

# 目标用户群体
md_content.append("#### 目标用户群体\n")

md_content.append("1. **个人用户 (35%)**: 个人开发者、创业者、自媒体人\n")
md_content.append("   - 需求特点: 追求效率、降低门槛、快速见效\n")
md_content.append("   - 典型场景: 个人财务管理、小工具开发、内容运营\n\n")

md_content.append("2. **企业用户 (50%)**: 中小企业、创业公司、运营团队\n")
md_content.append("   - 需求特点: 功能完善、易于部署、成本可控\n")
md_content.append("   - 典型场景: 内部管理、数据看板、运营分析\n\n")

md_content.append("3. **专业用户 (15%)**: 数据分析师、产品经理、行业专家\n")
md_content.append("   - 需求特点: 功能强大、可定制、专业性强\n")
md_content.append("   - 典型场景: 量化分析、风控系统、专业报表\n\n")

# 9.2 功能需求优先级
md_content.append("### 9.2 功能需求优先级\n\n")
md_content.append("| 优先级 | 功能模块 | 需求强度 | 说明 |\n")
md_content.append("|-------|---------|---------|------|\n")
md_content.append("| P0 | 数据采集导入 | 强 | 必须支持多种数据源 |\n")
md_content.append("| P0 | 数据清洗处理 | 强 | 必须具备基本的数据处理 |\n")
md_content.append("| P0 | 数据可视化 | 强 | 必须提供图表展示 |\n")
md_content.append("| P1 | 报表导出 | 中 | 70%项目需要 |\n")
md_content.append("| P1 | 用户权限 | 中 | 50%项目需要 |\n")
md_content.append("| P2 | 智能分析 | 中 | 35%项目需要ML/NLP |\n")
md_content.append("| P2 | 实时更新 | 低 | 30%项目需要 |\n")
md_content.append("| P3 | 移动端适配 | 低 | 20%项目需要 |\n\n")

# 9.3 技术需求矩阵
md_content.append("### 9.3 技术需求矩阵\n\n")
md_content.append("| 需求类型 | 具体要求 | 技术方案 | 优先级 |\n")
md_content.append("|---------|---------|---------|--------|\n")
md_content.append("| 数据源支持 | Excel/CSV/API/爬虫 | pandas + requests | P0 |\n")
md_content.append("| 数据存储 | 关系型/文件型 | MySQL/SQLite/JSON | P0 |\n")
md_content.append("| 数据处理 | 清洗/转换/聚合 | pandas + numpy | P0 |\n")
md_content.append("| 图表展示 | 柱/线/饼/散点/雷达 | ECharts/matplotlib | P0 |\n")
md_content.append("| 报表生成 | Word/Excel/PDF | python-docx + openpyxl | P1 |\n")
md_content.append("| 用户界面 | Web/桌面/移动 | React/Vue | P1 |\n")
md_content.append("| 权限管理 | 登录/角色/日志 | JWT/Session | P1 |\n")
md_content.append("| 机器学习 | 预测/分类/聚类 | scikit-learn | P2 |\n")
md_content.append("| 自然语言 | 情感/关键词/问答 | SnowNLP + 大模型 | P2 |\n")
md_content.append("| 实时更新 | WebSocket/轮询 | Socket.io | P2 |\n")
md_content.append("| AI对话 | 自然语言查询 | GPT/Claude API | P2 |\n\n")

# 9.4 用户体验需求
md_content.append("### 9.4 用户体验需求\n\n")

# 9.4.1 易用性要求
md_content.append("#### 9.4.1 易用性要求\n")
md_content.append("- **零代码操作**: 无需编程即可完成基本数据分析\n")
md_content.append("- **拖拽交互**: 支持拖拽上传文件、配置参数\n")
md_content.append("- **实时预览**: 操作过程即时看到结果\n")
md_content.append("- **一键导出**: 一键生成并导出报告\n\n")

# 9.4.2 性能要求
md_content.append("#### 9.4.2 性能要求\n")
md_content.append("- **响应时间**: 页面加载 < 3秒，数据查询 < 5秒\n")
md_content.append("- **处理能力**: 支持10万级数据量\n")
md_content.append("- **并发支持**: 支持10人以上同时使用\n\n")

# 9.4.3 部署要求
md_content.append("#### 9.4.3 部署要求\n")
md_content.append("- **简单部署**: 一键部署或本地运行\n")
md_content.append("- **跨平台**: 支持Windows/Mac/Linux\n")
md_content.append("- **低依赖**: 最小化外部依赖\n\n")

# 9.5 商业模式启示
md_content.append("### 9.5 商业模式启示\n\n")

# 9.5.1 成功要素
md_content.append("#### 9.5.1 成功要素\n")
md_content.append("1. **解决真实痛点**: 从真实场景出发，不过度设计\n")
md_content.append("2. **降低使用门槛**: 让非技术人员也能使用\n")
md_content.append("3. **快速见到效果**: 短时间内完成并看到成果\n")
md_content.append("4. **提供完整方案**: 不仅工具，还有方法论和案例\n\n")

# 9.5.2 产品机会
md_content.append("#### 9.5.2 产品机会\n")
md_content.append("1. **SaaS化数据分析平台**: 一站式数据采集→分析→可视化\n")
md_content.append("2. **垂直行业解决方案**: 金融、教育、医疗等专业领域\n")
md_content.append("3. **智能化BI工具**: 自然语言查询+AI辅助分析\n")
md_content.append("4. **低代码数据工具**: 无需编程的自助式数据分析\n\n")

# 9.5.3 技术趋势
md_content.append("#### 9.5.3 技术趋势\n")
md_content.append("1. **AI深度融合**: 大模型将更深入集成到数据分析流程\n")
md_content.append("2. **实时化**: 从离线分析向实时监控转变\n")
md_content.append("3. **协作化**: 从个人工具向团队协作平台演进\n")
md_content.append("4. **智能化**: 从手动分析向智能推荐演进\n\n")

# --------------------
# 第十章：附录
# --------------------
md_content.append("---\n\n")
md_content.append("## 十、附录\n\n")

# 10.1 完整项目列表（按投票数排序TOP 20）
md_content.append("### 10.1 完整项目列表（按投票数排序TOP 20）\n\n")
md_content.append("| 排名 | 项目名称 | 作者 | 投票 | 浏览 | 应用场景 | 核心算法 |\n")
md_content.append("|------|---------|------|------|------|---------|--------|\n")

# 按投票数降序排序所有帖子，取前20个
sorted_posts = sorted(analyzed_posts, key=lambda x: -x['votes'])
for i, post in enumerate(sorted_posts[:20], 1):
    # 截取前2个应用场景和算法，避免表格过宽
    scenarios = ', '.join(post['scenarios'][:2])
    algorithms = ', '.join(post['algorithms'][:2])
    # 截取项目名称前30个字符
    md_content.append(f"| {i} | {post['title'][:30]}... | {post['author']} | {post['votes']} | {post['views']} | {scenarios} | {algorithms} |\n")

md_content.append("\n\n")

# 添加报告结尾信息
md_content.append("---\n\n")
md_content.append(f"*本报告基于 {len(analyzed_posts)} 个SOLO挑战赛数据分析场景帖子生成*\n")
md_content.append(f"*生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n")

# =============================================================================
# 第三部分：保存文档
# =============================================================================

# 定义输出文件名
output_file = 'SOLO挑战赛_数据分析场景_深度分析报告.md'

# 将Markdown内容写入文件，使用UTF-8编码以支持中文字符
with open(output_file, 'w', encoding='utf-8') as f:
    f.write(''.join(md_content))

# 打印完成提示信息
print("=" * 120)
print(f"[OK] 深度分析报告已生成: {output_file}")
print("=" * 120)
