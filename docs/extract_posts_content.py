import pandas as pd
from datetime import datetime

# 读取Excel文件
excel_file = 'SOLO挑战赛作品集_数据表_总表.xlsx'
df = pd.read_excel(excel_file, sheet_name='数据表')

# 筛选"数据分析"场景的帖子
df_data_analysis = df[df['场景'] == '数据分析'].copy()

print("=" * 120)
print("SOLO挑战赛 - 数据分析场景帖子内容提取")
print("=" * 120)
print(f"\n总计找到 {len(df_data_analysis)} 条数据分析场景帖子\n")

# 准备Markdown格式输出
md_content = []
md_content.append("# SOLO挑战赛 - 数据分析场景帖子内容汇总\n")
md_content.append(f"**提取时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
md_content.append(f"**总帖子数**: {len(df_data_analysis)}\n")
md_content.append("---\n\n")

# 按浏览量排序
df_sorted = df_data_analysis.sort_values('浏览量', ascending=False)

for idx, (df_idx, row) in enumerate(df_sorted.iterrows(), 1):
    post_content = []
    post_content.append(f"## 【帖子 {idx}】{row['标题']}\n")

    post_content.append(f"**基础信息**\n")
    post_content.append(f"- **TopicID**: {row['TopicID']}\n")
    post_content.append(f"- **帖子链接**: {row['帖子链接']}\n")
    post_content.append(f"- **作者**: {row['作者']}\n")
    post_content.append(f"- **赛道**: {row['赛道']}\n")
    post_content.append(f"- **行业**: {row['行业']}\n")
    post_content.append(f"- **职业**: {row['职业']}\n")
    post_content.append(f"- **场景**: {row['场景']}\n")

    post_content.append(f"\n**互动数据**\n")
    post_content.append(f"- **浏览量**: {row['浏览量']}\n")
    post_content.append(f"- **回复数**: {row['回复数']}\n")
    post_content.append(f"- **投票数**: {row['投票数']}\n")
    post_content.append(f"- **点赞数**: {row['点赞数']}\n")

    if pd.notna(row['标签']):
        post_content.append(f"\n**标签**: {row['标签']}\n")

    if pd.notna(row['发布时间']):
        post_content.append(f"\n**发布时间**: {row['发布时间'].strftime('%Y-%m-%d %H:%M:%S')}\n")

    if pd.notna(row['最后回复时间']):
        post_content.append(f"**最后回复时间**: {row['最后回复时间'].strftime('%Y-%m-%d %H:%M:%S')}\n")

    if pd.notna(row['是否置顶']):
        post_content.append(f"**是否置顶**: {'是' if row['是否置顶'] == 1 else '否'}\n")

    if pd.notna(row['作品简介']):
        post_content.append(f"\n---\n\n## 作品简介\n\n{row['作品简介']}\n")

    if pd.notna(row['作品亮点']):
        post_content.append(f"\n## 作品亮点\n\n{row['作品亮点']}\n")

    if pd.notna(row['摘要']):
        post_content.append(f"\n## 摘要\n\n{row['摘要']}\n")

    post_content.append(f"\n{'=' * 120}\n")

    post_text = ''.join(post_content)
    md_content.append(post_text)

    if idx <= 10:  # 先打印前10个帖子内容预览
        print(post_text)

# 保存完整内容到Markdown文件
output_file = 'SOLO挑战赛_数据分析场景_帖子内容汇总.md'
with open(output_file, 'w', encoding='utf-8') as f:
    f.write(''.join(md_content))

print(f"\n{'=' * 120}")
print(f"✅ 内容提取完成！")
print(f"✅ 完整内容已保存到: {output_file}")
print(f"✅ 共提取 {len(df_data_analysis)} 条帖子内容")
print(f"{'=' * 120}\n")

# 同时保存为JSON格式，便于后续程序处理
import json

posts_json = []
for df_idx, row in df_sorted.iterrows():
    post = {
        "topic_id": int(row['TopicID']),
        "title": str(row['标题']),
        "post_link": str(row['帖子链接']),
        "author": str(row['作者']),
        "track": str(row['赛道']),
        "industry": str(row['行业']),
        "profession": str(row['职业']),
        "scenario": str(row['场景']),
        "views": int(row['浏览量']),
        "replies": int(row['回复数']),
        "votes": int(row['投票数']),
        "likes": int(row['点赞数']),
        "tags": str(row['标签']) if pd.notna(row['标签']) else "",
        "publish_time": row['发布时间'].strftime('%Y-%m-%d %H:%M:%S') if pd.notna(row['发布时间']) else None,
        "last_reply_time": row['最后回复时间'].strftime('%Y-%m-%d %H:%M:%S') if pd.notna(row['最后回复时间']) else None,
        "is_pinned": int(row['是否置顶']) if pd.notna(row['是否置顶']) else 0,
        "brief": str(row['作品简介']) if pd.notna(row['作品简介']) else "",
        "highlights": str(row['作品亮点']) if pd.notna(row['作品亮点']) else "",
        "summary": str(row['摘要']) if pd.notna(row['摘要']) else "",
        "full_content": f"{str(row['作品简介']) if pd.notna(row['作品简介']) else ''}\n\n{str(row['作品亮点']) if pd.notna(row['作品亮点']) else ''}\n\n{str(row['摘要']) if pd.notna(row['摘要']) else ''}"
    }
    posts_json.append(post)

json_output_file = 'SOLO挑战赛_数据分析场景_帖子内容汇总.json'
with open(json_output_file, 'w', encoding='utf-8') as f:
    json.dump({
        "extract_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "total_posts": len(posts_json),
        "posts": posts_json
    }, f, ensure_ascii=False, indent=2)

print(f"✅ JSON格式数据已保存到: {json_output_file}")

# 生成统计摘要
print("\n" + "=" * 80)
print("📊 数据统计摘要")
print("=" * 80)
print(f"总帖子数: {len(df_data_analysis)}")
print(f"总浏览量: {df_data_analysis['浏览量'].sum()}")
print(f"总回复数: {df_data_analysis['回复数'].sum()}")
print(f"总投票数: {df_data_analysis['投票数'].sum()}")
print(f"总点赞数: {df_data_analysis['点赞数'].sum()}")
print("\n赛道分布:")
for track, count in df_data_analysis['赛道'].value_counts().items():
    print(f"  - {track}: {count} ({count/len(df_data_analysis)*100:.1f}%)")
print("\n行业分布:")
for industry, count in df_data_analysis['行业'].value_counts().items():
    print(f"  - {industry}: {count} ({count/len(df_data_analysis)*100:.1f}%)")
print("\n职业分布:")
for profession, count in df_data_analysis['职业'].value_counts().items():
    print(f"  - {profession}: {count} ({count/len(df_data_analysis)*100:.1f}%)")
print("=" * 80)
