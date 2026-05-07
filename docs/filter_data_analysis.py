import pandas as pd

# 读取Excel文件
excel_file = 'SOLO挑战赛作品集_数据表_总表.xlsx'
df = pd.read_excel(excel_file, sheet_name='数据表')

print("=" * 100)
print("SOLO挑战赛作品集 - 数据分析场景帖子筛选")
print("=" * 100)
print(f"\n总数据量: {len(df)} 条")
print(f"字段列表: {df.columns.tolist()}")

# 筛选"数据分析"场景的帖子
df_data_analysis = df[df['场景'] == '数据分析'].copy()
print(f"\n数据分析场景帖子数量: {len(df_data_analysis)} 条")

print("\n" + "=" * 100)
print("数据分析场景帖子详情:")
print("=" * 100)

# 遍历所有数据分析场景的帖子
for idx, row in df_data_analysis.iterrows():
    print(f"\n【帖子 {idx + 1}】")
    print("-" * 100)
    print(f"TopicID: {row['TopicID']}")
    print(f"赛道: {row['赛道']}")
    print(f"行业: {row['行业']}")
    print(f"职业: {row['职业']}")
    print(f"场景: {row['场景']}")
    print(f"标题: {row['标题']}")
    print(f"帖子链接: {row['帖子链接']}")
    print(f"作者: {row['作者']}")
    print(f"作品简介: {str(row['作品简介'])[:200]}..." if len(str(row['作品简介'])) > 200 else f"作品简介: {row['作品简介']}")
    print(f"作品亮点: {str(row['作品亮点'])[:300]}..." if len(str(row['作品亮点'])) > 300 else f"作品亮点: {row['作品亮点']}")
    print(f"浏览量: {row['浏览量']}")
    print(f"回复数: {row['回复数']}")
    print(f"投票数: {row['投票数']}")
    print(f"标签: {row['标签']}")
    print(f"点赞数: {row['点赞数']}")
    print(f"发布时间: {row['发布时间']}")
    print(f"最后回复时间: {row['最后回复时间']}")
    print(f"是否置顶: {row['是否置顶']}")
    print(f"摘要: {str(row['摘要'])[:300]}..." if len(str(row['摘要'])) > 300 else f"摘要: {row['摘要']}")

# 保存筛选结果
df_data_analysis.to_excel('SOLO挑战赛_数据分析场景_筛选结果.xlsx', index=False)
print("\n" + "=" * 100)
print(f"筛选结果已保存到: SOLO挑战赛_数据分析场景_筛选结果.xlsx")
print("=" * 100)

# 统计信息
print("\n统计信息:")
print(f"- 数据分析场景帖子总数: {len(df_data_analysis)}")
print(f"- 总浏览量: {df_data_analysis['浏览量'].sum()}")
print(f"- 总回复数: {df_data_analysis['回复数'].sum()}")
print(f"- 总投票数: {df_data_analysis['投票数'].sum()}")
print(f"- 总点赞数: {df_data_analysis['点赞数'].sum()}")
print(f"- 赛道分布:\n{df_data_analysis['赛道'].value_counts()}")
print(f"- 行业分布:\n{df_data_analysis['行业'].value_counts()}")
print(f"- 职业分布:\n{df_data_analysis['职业'].value_counts()}")
