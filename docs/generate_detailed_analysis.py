import pandas as pd
import json
from datetime import datetime

# 读取Excel文件
excel_file = 'SOLO挑战赛作品集_数据表_总表.xlsx'
df = pd.read_excel(excel_file, sheet_name='数据表')

# 筛选"数据分析"场景的帖子
df_data_analysis = df[df['场景'] == '数据分析'].copy()

# 创建详细分析结果
result = {
    "metadata": {
        "total_posts": len(df_data_analysis),
        "total_views": int(df_data_analysis['浏览量'].sum()),
        "total_replies": int(df_data_analysis['回复数'].sum()),
        "total_votes": int(df_data_analysis['投票数'].sum()),
        "total_likes": int(df_data_analysis['点赞数'].sum()),
        "date_range": {
            "start": df_data_analysis['发布时间'].min().strftime('%Y-%m-%d') if pd.notna(df_data_analysis['发布时间'].min()) else None,
            "end": df_data_analysis['发布时间'].max().strftime('%Y-%m-%d') if pd.notna(df_data_analysis['发布时间'].max()) else None
        }
    },
    "track_distribution": df_data_analysis['赛道'].value_counts().to_dict(),
    "industry_distribution": df_data_analysis['行业'].value_counts().to_dict(),
    "profession_distribution": df_data_analysis['职业'].value_counts().to_dict(),
    "top_posts_by_votes": [],
    "top_posts_by_views": [],
    "all_posts": []
}

# TOP帖子按投票数排序
df_sorted_by_votes = df_data_analysis.sort_values('投票数', ascending=False).head(20)
for idx, row in df_sorted_by_votes.iterrows():
    result["top_posts_by_votes"].append({
        "rank": idx + 1,
        "topic_id": int(row['TopicID']),
        "title": str(row['标题']),
        "author": str(row['作者']),
        "votes": int(row['投票数']),
        "views": int(row['浏览量']),
        "replies": int(row['回复数']),
        "likes": int(row['点赞数']),
        "track": str(row['赛道']),
        "industry": str(row['行业']),
        "profession": str(row['职业']),
        "tags": str(row['标签']),
        "brief": str(row['作品简介'])[:200] if pd.notna(row['作品简介']) else "",
        "highlights": str(row['作品亮点'])[:300] if pd.notna(row['作品亮点']) else ""
    })

# TOP帖子按浏览量排序
df_sorted_by_views = df_data_analysis.sort_values('浏览量', ascending=False).head(20)
for idx, row in df_sorted_by_views.iterrows():
    result["top_posts_by_views"].append({
        "rank": idx + 1,
        "topic_id": int(row['TopicID']),
        "title": str(row['标题']),
        "author": str(row['作者']),
        "votes": int(row['投票数']),
        "views": int(row['浏览量']),
        "replies": int(row['回复数']),
        "likes": int(row['点赞数']),
        "track": str(row['赛道']),
        "industry": str(row['行业']),
        "profession": str(row['职业']),
        "tags": str(row['标签']),
        "brief": str(row['作品简介'])[:200] if pd.notna(row['作品简介']) else "",
        "highlights": str(row['作品亮点'])[:300] if pd.notna(row['作品亮点']) else ""
    })

# 所有帖子详细信息
for idx, row in df_data_analysis.iterrows():
    post = {
        "index": idx + 1,
        "topic_id": int(row['TopicID']),
        "title": str(row['标题']),
        "author": str(row['作者']),
        "track": str(row['赛道']),
        "industry": str(row['行业']),
        "profession": str(row['职业']),
        "scenario": str(row['场景']),
        "post_link": str(row['帖子链接']),
        "brief": str(row['作品简介']) if pd.notna(row['作品简介']) else "",
        "highlights": str(row['作品亮点']) if pd.notna(row['作品亮点']) else "",
        "views": int(row['浏览量']),
        "replies": int(row['回复数']),
        "votes": int(row['投票数']),
        "tags": str(row['标签']),
        "likes": int(row['点赞数']),
        "publish_time": row['发布时间'].strftime('%Y-%m-%d %H:%M:%S') if pd.notna(row['发布时间']) else None,
        "last_reply_time": row['最后回复时间'].strftime('%Y-%m-%d %H:%M:%S') if pd.notna(row['最后回复时间']) else None,
        "is_pinned": int(row['是否置顶']),
        "summary": str(row['摘要'])[:500] if pd.notna(row['摘要']) else "",
        "author_role": str(row['作者 (人员 )']) if pd.notna(row['作者 (人员 )']) else ""
    }
    result["all_posts"].append(post)

# 保存为JSON文件
with open('SOLO挑战赛_数据分析场景_详细数据.json', 'w', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print("详细数据已保存到 SOLO挑战赛_数据分析场景_详细数据.json")

# 创建一个Markdown表格文件，包含所有帖子的详细列表
with open('SOLO挑战赛_数据分析场景_帖子列表.md', 'w', encoding='utf-8') as f:
    f.write("# SOLO挑战赛 - 数据分析场景完整帖子列表\n\n")
    f.write(f"- **总帖子数**: {len(df_data_analysis)}\n")
    f.write(f"- **总浏览量**: {df_data_analysis['浏览量'].sum()}\n")
    f.write(f"- **总回复数**: {df_data_analysis['回复数'].sum()}\n")
    f.write(f"- **总投票数**: {df_data_analysis['投票数'].sum()}\n")
    f.write(f"- **总点赞数**: {df_data_analysis['点赞数'].sum()}\n\n")
    f.write("---\n\n")
    f.write("## 完整帖子列表（按发布时间排序）\n\n")
    
    # 按发布时间排序
    df_sorted_by_time = df_data_analysis.sort_values('发布时间')
    for idx, row in df_sorted_by_time.iterrows():
        f.write(f"### {idx + 1}. {row['标题']}\n\n")
        f.write(f"- **TopicID**: {row['TopicID']}\n")
        f.write(f"- **作者**: {row['作者']}\n")
        f.write(f"- **赛道**: {row['赛道']}\n")
        f.write(f"- **行业**: {row['行业']}\n")
        f.write(f"- **职业**: {row['职业']}\n")
        f.write(f"- **浏览量**: {row['浏览量']} | **回复数**: {row['回复数']} | **投票数**: {row['投票数']} | **点赞数**: {row['点赞数']}\n")
        f.write(f"- **标签**: {row['标签']}\n")
        f.write(f"- **发布时间**: {row['发布时间'].strftime('%Y-%m-%d %H:%M:%S') if pd.notna(row['发布时间']) else '未知'}\n\n")
        
        if pd.notna(row['作品简介']):
            f.write(f"- **作品简介**: {row['作品简介']}\n\n")
        if pd.notna(row['作品亮点']):
            f.write(f"- **作品亮点**: {row['作品亮点']}\n\n")
        f.write("---\n\n")

print("帖子列表已保存到 SOLO挑战赛_数据分析场景_帖子列表.md")
