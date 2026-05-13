"""
模块名称: extract_posts_content.py
功能说明: SOLO挑战赛帖子内容提取工具
    本脚本用于从Excel文件中提取"数据分析"场景的帖子内容，
    并将提取的内容保存为Markdown和JSON两种格式，便于后续分析和处理。

主要功能:
    1. 读取Excel文件中的帖子数据
    2. 筛选"数据分析"场景的帖子
    3. 按浏览量排序
    4. 生成Markdown格式的汇总文档
    5. 生成JSON格式的结构化数据
    6. 输出数据统计摘要

依赖库:
    - pandas: 用于Excel文件读取和数据处理
    - datetime: 用于时间格式化
    - json: 用于JSON数据输出

作者: DataMind Team
创建时间: 2024
"""

import pandas as pd
from datetime import datetime

# =============================================================================
# 第一部分：数据读取与筛选
# =============================================================================

# 定义输入Excel文件路径
excel_file = 'SOLO挑战赛作品集_数据表_总表.xlsx'

# 读取Excel文件中的'数据表'工作表
# read_excel函数会自动识别文件格式，返回DataFrame对象
df = pd.read_excel(excel_file, sheet_name='数据表')

# 筛选"数据分析"场景的帖子
# 使用布尔索引筛选出场景列等于'数据分析'的行
# copy()方法创建副本，避免SettingWithCopy警告
df_data_analysis = df[df['场景'] == '数据分析'].copy()

# 打印程序标题和基本信息到控制台
print("=" * 120)
print("SOLO挑战赛 - 数据分析场景帖子内容提取")
print("=" * 120)
print(f"\n总计找到 {len(df_data_analysis)} 条数据分析场景帖子\n")

# =============================================================================
# 第二部分：生成Markdown格式文档
# =============================================================================

# 初始化Markdown内容列表，用于存储所有Markdown格式的内容
md_content = []

# 添加Markdown文档标题和元信息
md_content.append("# SOLO挑战赛 - 数据分析场景帖子内容汇总\n")
md_content.append(f"**提取时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
md_content.append(f"**总帖子数**: {len(df_data_analysis)}\n")
md_content.append("---\n\n")

# 按浏览量降序排序帖子
# ascending=False表示降序排列，浏览量高的排在前面
df_sorted = df_data_analysis.sort_values('浏览量', ascending=False)

# 遍历排序后的帖子数据，生成每个帖子的Markdown内容
# enumerate从1开始计数，同时获取DataFrame的索引和行数据
for idx, (df_idx, row) in enumerate(df_sorted.iterrows(), 1):
    # 初始化单个帖子的内容列表
    post_content = []
    
    # 添加帖子标题（二级标题格式）
    post_content.append(f"## 【帖子 {idx}】{row['标题']}\n")

    # 添加基础信息部分
    post_content.append(f"**基础信息**\n")
    post_content.append(f"- **TopicID**: {row['TopicID']}\n")
    post_content.append(f"- **帖子链接**: {row['帖子链接']}\n")
    post_content.append(f"- **作者**: {row['作者']}\n")
    post_content.append(f"- **赛道**: {row['赛道']}\n")
    post_content.append(f"- **行业**: {row['行业']}\n")
    post_content.append(f"- **职业**: {row['职业']}\n")
    post_content.append(f"- **场景**: {row['场景']}\n")

    # 添加互动数据部分
    post_content.append(f"\n**互动数据**\n")
    post_content.append(f"- **浏览量**: {row['浏览量']}\n")
    post_content.append(f"- **回复数**: {row['回复数']}\n")
    post_content.append(f"- **投票数**: {row['投票数']}\n")
    post_content.append(f"- **点赞数**: {row['点赞数']}\n")

    # 添加标签信息（如果存在）
    # pd.notna()检查值是否为非空值（非NaN）
    if pd.notna(row['标签']):
        post_content.append(f"\n**标签**: {row['标签']}\n")

    # 添加发布时间（如果存在）
    # strftime将datetime对象格式化为字符串
    if pd.notna(row['发布时间']):
        post_content.append(f"\n**发布时间**: {row['发布时间'].strftime('%Y-%m-%d %H:%M:%S')}\n")

    # 添加最后回复时间（如果存在）
    if pd.notna(row['最后回复时间']):
        post_content.append(f"**最后回复时间**: {row['最后回复时间'].strftime('%Y-%m-%d %H:%M:%S')}\n")

    # 添加置顶状态（如果存在）
    # 1表示置顶，其他值表示未置顶
    if pd.notna(row['是否置顶']):
        post_content.append(f"**是否置顶**: {'是' if row['是否置顶'] == 1 else '否'}\n")

    # 添加作品简介（如果存在）
    if pd.notna(row['作品简介']):
        post_content.append(f"\n---\n\n## 作品简介\n\n{row['作品简介']}\n")

    # 添加作品亮点（如果存在）
    if pd.notna(row['作品亮点']):
        post_content.append(f"\n## 作品亮点\n\n{row['作品亮点']}\n")

    # 添加摘要（如果存在）
    if pd.notna(row['摘要']):
        post_content.append(f"\n## 摘要\n\n{row['摘要']}\n")

    # 添加分隔线，区分不同帖子
    post_content.append(f"\n{'=' * 120}\n")

    # 将列表转换为字符串
    post_text = ''.join(post_content)
    # 添加到总内容列表
    md_content.append(post_text)

    # 打印前10个帖子的内容预览到控制台
    if idx <= 10:
        print(post_text)

# =============================================================================
# 第三部分：保存Markdown文件
# =============================================================================

# 定义输出Markdown文件路径
output_file = 'SOLO挑战赛_数据分析场景_帖子内容汇总.md'

# 以UTF-8编码写入文件，确保中文字符正确显示
with open(output_file, 'w', encoding='utf-8') as f:
    f.write(''.join(md_content))

# 打印完成信息到控制台
print(f"\n{'=' * 120}")
print(f"✅ 内容提取完成！")
print(f"✅ 完整内容已保存到: {output_file}")
print(f"✅ 共提取 {len(df_data_analysis)} 条帖子内容")
print(f"{'=' * 120}\n")

# =============================================================================
# 第四部分：生成JSON格式数据
# =============================================================================

import json

# 初始化JSON数据列表，用于存储结构化数据
posts_json = []

# 遍历排序后的帖子数据，构建JSON对象
for df_idx, row in df_sorted.iterrows():
    # 构建单个帖子的字典对象
    post = {
        "topic_id": int(row['TopicID']),                    # 帖子ID，转换为整数
        "title": str(row['标题']),                           # 帖子标题
        "post_link": str(row['帖子链接']),                   # 帖子链接
        "author": str(row['作者']),                          # 作者名称
        "track": str(row['赛道']),                           # 所属赛道
        "industry": str(row['行业']),                        # 所属行业
        "profession": str(row['职业']),                      # 作者职业
        "scenario": str(row['场景']),                        # 应用场景
        "views": int(row['浏览量']),                         # 浏览量，转换为整数
        "replies": int(row['回复数']),                       # 回复数，转换为整数
        "votes": int(row['投票数']),                         # 投票数，转换为整数
        "likes": int(row['点赞数']),                         # 点赞数，转换为整数
        "tags": str(row['标签']) if pd.notna(row['标签']) else "",  # 标签，空值处理为空字符串
        "publish_time": row['发布时间'].strftime('%Y-%m-%d %H:%M:%S') if pd.notna(row['发布时间']) else None,  # 发布时间
        "last_reply_time": row['最后回复时间'].strftime('%Y-%m-%d %H:%M:%S') if pd.notna(row['最后回复时间']) else None,  # 最后回复时间
        "is_pinned": int(row['是否置顶']) if pd.notna(row['是否置顶']) else 0,  # 是否置顶，默认为0
        "brief": str(row['作品简介']) if pd.notna(row['作品简介']) else "",     # 作品简介
        "highlights": str(row['作品亮点']) if pd.notna(row['作品亮点']) else "",  # 作品亮点
        "summary": str(row['摘要']) if pd.notna(row['摘要']) else "",           # 摘要
        # 合并所有文本内容，便于全文检索
        "full_content": f"{str(row['作品简介']) if pd.notna(row['作品简介']) else ''}\n\n{str(row['作品亮点']) if pd.notna(row['作品亮点']) else ''}\n\n{str(row['摘要']) if pd.notna(row['摘要']) else ''}"
    }
    posts_json.append(post)

# 定义输出JSON文件路径
json_output_file = 'SOLO挑战赛_数据分析场景_帖子内容汇总.json'

# 以UTF-8编码写入JSON文件
# ensure_ascii=False确保中文字符不被转义为Unicode编码
# indent=2设置缩进为2个空格，便于阅读
with open(json_output_file, 'w', encoding='utf-8') as f:
    json.dump({
        "extract_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),  # 提取时间
        "total_posts": len(posts_json),                               # 帖子总数
        "posts": posts_json                                           # 帖子列表
    }, f, ensure_ascii=False, indent=2)

print(f"✅ JSON格式数据已保存到: {json_output_file}")

# =============================================================================
# 第五部分：生成统计摘要
# =============================================================================

print("\n" + "=" * 80)
print("📊 数据统计摘要")
print("=" * 80)

# 输出基本统计数据
print(f"总帖子数: {len(df_data_analysis)}")
print(f"总浏览量: {df_data_analysis['浏览量'].sum()}")
print(f"总回复数: {df_data_analysis['回复数'].sum()}")
print(f"总投票数: {df_data_analysis['投票数'].sum()}")
print(f"总点赞数: {df_data_analysis['点赞数'].sum()}")

# 输出赛道分布统计
# value_counts()统计每个唯一值的出现次数
print("\n赛道分布:")
for track, count in df_data_analysis['赛道'].value_counts().items():
    # 计算百分比并保留一位小数
    print(f"  - {track}: {count} ({count/len(df_data_analysis)*100:.1f}%)")

# 输出行业分布统计
print("\n行业分布:")
for industry, count in df_data_analysis['行业'].value_counts().items():
    print(f"  - {industry}: {count} ({count/len(df_data_analysis)*100:.1f}%)")

# 输出职业分布统计
print("\n职业分布:")
for profession, count in df_data_analysis['职业'].value_counts().items():
    print(f"  - {profession}: {count} ({count/len(df_data_analysis)*100:.1f}%)")

print("=" * 80)
