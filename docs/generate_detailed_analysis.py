#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模块名称: generate_detailed_analysis.py
功能说明: SOLO挑战赛数据分析场景数据提取与处理模块
    该模块用于读取SOLO挑战赛的Excel数据文件，筛选出"数据分析"场景的相关帖子，
    并对数据进行统计分析和格式化输出。生成JSON格式的详细数据文件和Markdown格式的帖子列表。

主要功能:
    1. 读取Excel文件中的数据表
    2. 筛选"数据分析"场景的帖子
    3. 统计各类指标（浏览量、回复数、投票数、点赞数等）
    4. 分析赛道、行业、职业的分布情况
    5. 提取投票数和浏览量TOP20的帖子
    6. 生成JSON格式的详细数据文件
    7. 生成Markdown格式的帖子列表文档

依赖库:
    - pandas: 用于数据读取和处理
    - json: 用于JSON数据序列化
    - datetime: 用于日期时间处理

输入文件:
    - SOLO挑战赛作品集_数据表_总表.xlsx: 包含所有帖子数据的Excel文件

输出文件:
    - SOLO挑战赛_数据分析场景_详细数据.json: JSON格式的详细统计数据
    - SOLO挑战赛_数据分析场景_帖子列表.md: Markdown格式的帖子列表文档

作者: DataMind Team
日期: 2024
"""

import pandas as pd
import json
from datetime import datetime


# ==================== 数据读取与筛选 ====================

# 读取Excel文件
# 文件名: SOLO挑战赛作品集_数据表_总表.xlsx
# sheet_name='数据表': 指定读取名为"数据表"的工作表
excel_file = 'SOLO挑战赛作品集_数据表_总表.xlsx'
df = pd.read_excel(excel_file, sheet_name='数据表')

# 筛选"数据分析"场景的帖子
# 使用布尔索引筛选出场景列等于"数据分析"的行
# .copy() 创建副本以避免SettingWithCopy警告
df_data_analysis = df[df['场景'] == '数据分析'].copy()


# ==================== 元数据统计 ====================

# 创建详细分析结果字典
# 包含元数据、分布统计、TOP帖子列表等
result = {
    "metadata": {
        # 统计帖子总数
        "total_posts": len(df_data_analysis),
        # 统计总浏览量（使用int转换确保JSON序列化）
        "total_views": int(df_data_analysis['浏览量'].sum()),
        # 统计总回复数
        "total_replies": int(df_data_analysis['回复数'].sum()),
        # 统计总投票数
        "total_votes": int(df_data_analysis['投票数'].sum()),
        # 统计总点赞数
        "total_likes": int(df_data_analysis['点赞数'].sum()),
        # 日期范围统计
        "date_range": {
            # 最早发布时间，处理空值情况
            "start": df_data_analysis['发布时间'].min().strftime('%Y-%m-%d') if pd.notna(df_data_analysis['发布时间'].min()) else None,
            # 最晚发布时间，处理空值情况
            "end": df_data_analysis['发布时间'].max().strftime('%Y-%m-%d') if pd.notna(df_data_analysis['发布时间'].max()) else None
        }
    },
    # 赛道分布统计：使用value_counts()统计各赛道的帖子数量
    "track_distribution": df_data_analysis['赛道'].value_counts().to_dict(),
    # 行业分布统计
    "industry_distribution": df_data_analysis['行业'].value_counts().to_dict(),
    # 职业分布统计
    "profession_distribution": df_data_analysis['职业'].value_counts().to_dict(),
    # TOP帖子（按投票数排序）列表，初始为空
    "top_posts_by_votes": [],
    # TOP帖子（按浏览量排序）列表，初始为空
    "top_posts_by_views": [],
    # 所有帖子详细信息列表，初始为空
    "all_posts": []
}


# ==================== TOP帖子统计（按投票数） ====================

# 按投票数降序排序，取前20条
# ascending=False: 降序排列
# .head(20): 取前20条记录
df_sorted_by_votes = df_data_analysis.sort_values('投票数', ascending=False).head(20)

# 遍历排序后的数据，构建TOP帖子信息字典
for idx, row in df_sorted_by_votes.iterrows():
    result["top_posts_by_votes"].append({
        "rank": idx + 1,                    # 排名（使用原始索引+1）
        "topic_id": int(row['TopicID']),    # 帖子ID
        "title": str(row['标题']),           # 帖子标题
        "author": str(row['作者']),          # 作者名称
        "votes": int(row['投票数']),         # 投票数
        "views": int(row['浏览量']),         # 浏览量
        "replies": int(row['回复数']),       # 回复数
        "likes": int(row['点赞数']),         # 点赞数
        "track": str(row['赛道']),           # 所属赛道
        "industry": str(row['行业']),        # 所属行业
        "profession": str(row['职业']),      # 作者职业
        "tags": str(row['标签']),            # 帖子标签
        # 作品简介，截取前200字符，处理空值
        "brief": str(row['作品简介'])[:200] if pd.notna(row['作品简介']) else "",
        # 作品亮点，截取前300字符，处理空值
        "highlights": str(row['作品亮点'])[:300] if pd.notna(row['作品亮点']) else ""
    })


# ==================== TOP帖子统计（按浏览量） ====================

# 按浏览量降序排序，取前20条
df_sorted_by_views = df_data_analysis.sort_values('浏览量', ascending=False).head(20)

# 遍历排序后的数据，构建TOP帖子信息字典
for idx, row in df_sorted_by_views.iterrows():
    result["top_posts_by_views"].append({
        "rank": idx + 1,                    # 排名
        "topic_id": int(row['TopicID']),    # 帖子ID
        "title": str(row['标题']),           # 帖子标题
        "author": str(row['作者']),          # 作者名称
        "votes": int(row['投票数']),         # 投票数
        "views": int(row['浏览量']),         # 浏览量
        "replies": int(row['回复数']),       # 回复数
        "likes": int(row['点赞数']),         # 点赞数
        "track": str(row['赛道']),           # 所属赛道
        "industry": str(row['行业']),        # 所属行业
        "profession": str(row['职业']),      # 作者职业
        "tags": str(row['标签']),            # 帖子标签
        # 作品简介，截取前200字符
        "brief": str(row['作品简介'])[:200] if pd.notna(row['作品简介']) else "",
        # 作品亮点，截取前300字符
        "highlights": str(row['作品亮点'])[:300] if pd.notna(row['作品亮点']) else ""
    })


# ==================== 所有帖子详细信息 ====================

# 遍历所有数据分析场景的帖子
for idx, row in df_data_analysis.iterrows():
    post = {
        "index": idx + 1,                   # 序号
        "topic_id": int(row['TopicID']),    # 帖子ID
        "title": str(row['标题']),           # 帖子标题
        "author": str(row['作者']),          # 作者名称
        "track": str(row['赛道']),           # 所属赛道
        "industry": str(row['行业']),        # 所属行业
        "profession": str(row['职业']),      # 作者职业
        "scenario": str(row['场景']),        # 场景类型
        "post_link": str(row['帖子链接']),    # 帖子链接
        # 作品简介，完整内容，处理空值
        "brief": str(row['作品简介']) if pd.notna(row['作品简介']) else "",
        # 作品亮点，完整内容，处理空值
        "highlights": str(row['作品亮点']) if pd.notna(row['作品亮点']) else "",
        "views": int(row['浏览量']),         # 浏览量
        "replies": int(row['回复数']),       # 回复数
        "votes": int(row['投票数']),         # 投票数
        "tags": str(row['标签']),            # 帖子标签
        "likes": int(row['点赞数']),         # 点赞数
        # 发布时间，格式化为字符串，处理空值
        "publish_time": row['发布时间'].strftime('%Y-%m-%d %H:%M:%S') if pd.notna(row['发布时间']) else None,
        # 最后回复时间，格式化为字符串，处理空值
        "last_reply_time": row['最后回复时间'].strftime('%Y-%m-%d %H:%M:%S') if pd.notna(row['最后回复时间']) else None,
        "is_pinned": int(row['是否置顶']),    # 是否置顶（0或1）
        # 摘要，截取前500字符，处理空值
        "summary": str(row['摘要'])[:500] if pd.notna(row['摘要']) else "",
        # 作者角色信息，处理空值
        "author_role": str(row['作者 (人员 )']) if pd.notna(row['作者 (人员 )']) else ""
    }
    # 将帖子信息添加到结果列表
    result["all_posts"].append(post)


# ==================== 保存JSON文件 ====================

# 将结果保存为JSON文件
# encoding='utf-8': 确保中文字符正确编码
# ensure_ascii=False: 允许中文字符直接输出，不进行Unicode转义
# indent=2: 使用2个空格缩进，提高可读性
with open('SOLO挑战赛_数据分析场景_详细数据.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print("详细数据已保存到 SOLO挑战赛_数据分析场景_详细数据.json")


# ==================== 生成Markdown帖子列表 ====================

# 创建一个Markdown表格文件，包含所有帖子的详细列表
with open('SOLO挑战赛_数据分析场景_帖子列表.md', 'w', encoding='utf-8') as f:
    # 写入Markdown标题和元数据
    f.write("# SOLO挑战赛 - 数据分析场景完整帖子列表\n\n")
    f.write(f"- **总帖子数**: {len(df_data_analysis)}\n")
    f.write(f"- **总浏览量**: {df_data_analysis['浏览量'].sum()}\n")
    f.write(f"- **总回复数**: {df_data_analysis['回复数'].sum()}\n")
    f.write(f"- **总投票数**: {df_data_analysis['投票数'].sum()}\n")
    f.write(f"- **总点赞数**: {df_data_analysis['点赞数'].sum()}\n\n")
    f.write("---\n\n")
    f.write("## 完整帖子列表（按发布时间排序）\n\n")
    
    # 按发布时间升序排序
    df_sorted_by_time = df_data_analysis.sort_values('发布时间')
    
    # 遍历排序后的数据，写入Markdown格式
    for idx, row in df_sorted_by_time.iterrows():
        # 写入帖子标题（三级标题）
        f.write(f"### {idx + 1}. {row['标题']}\n\n")
        # 写入帖子基本信息
        f.write(f"- **TopicID**: {row['TopicID']}\n")
        f.write(f"- **作者**: {row['作者']}\n")
        f.write(f"- **赛道**: {row['赛道']}\n")
        f.write(f"- **行业**: {row['行业']}\n")
        f.write(f"- **职业**: {row['职业']}\n")
        # 写入统计数据
        f.write(f"- **浏览量**: {row['浏览量']} | **回复数**: {row['回复数']} | **投票数**: {row['投票数']} | **点赞数**: {row['点赞数']}\n")
        f.write(f"- **标签**: {row['标签']}\n")
        # 写入发布时间，处理空值
        f.write(f"- **发布时间**: {row['发布时间'].strftime('%Y-%m-%d %H:%M:%S') if pd.notna(row['发布时间']) else '未知'}\n\n")
        
        # 写入作品简介（如果存在）
        if pd.notna(row['作品简介']):
            f.write(f"- **作品简介**: {row['作品简介']}\n\n")
        # 写入作品亮点（如果存在）
        if pd.notna(row['作品亮点']):
            f.write(f"- **作品亮点**: {row['作品亮点']}\n\n")
        # 写入分隔线
        f.write("---\n\n")

print("帖子列表已保存到 SOLO挑战赛_数据分析场景_帖子列表.md")
