"""
SOLO挑战赛作品集数据分析脚本

模块说明:
    本脚本用于从SOLO挑战赛作品集的Excel文件中筛选出"数据分析"场景的帖子，
    并输出详细的帖子信息，同时保存筛选结果到新的Excel文件中。

功能:
    1. 读取SOLO挑战赛作品集数据表
    2. 筛选场景为"数据分析"的帖子
    3. 输出每个帖子的详细信息
    4. 保存筛选结果到新的Excel文件
    5. 输出统计信息（总数、浏览量、回复数等）

依赖:
    - pandas: 用于读取和处理Excel文件

作者: DataMind Team
日期: 2026-05-11
"""

import pandas as pd


def main():
    """
    主函数，执行数据分析场景帖子的筛选和输出
    
    功能流程:
        1. 读取Excel文件
        2. 筛选数据分析场景帖子
        3. 输出帖子详情
        4. 保存筛选结果
        5. 输出统计信息
    
    参数:
        无
    
    返回值:
        无
    """
    # ==================== 配置参数 ====================
    # 输入Excel文件路径
    excel_file = 'SOLO挑战赛作品集_数据表_总表.xlsx'
    # 输出Excel文件路径
    output_file = 'SOLO挑战赛_数据分析场景_筛选结果.xlsx'
    # 目标工作表名称
    sheet_name = '数据表'
    # 筛选条件：场景字段值
    target_scene = '数据分析'
    
    # ==================== 读取数据 ====================
    # 使用pandas读取Excel文件的指定工作表
    df = pd.read_excel(excel_file, sheet_name=sheet_name)
    
    # ==================== 输出文件基本信息 ====================
    print("=" * 100)
    print("SOLO挑战赛作品集 - 数据分析场景帖子筛选")
    print("=" * 100)
    print(f"\n总数据量: {len(df)} 条")  # 输出数据表总行数
    print(f"字段列表: {df.columns.tolist()}")  # 输出所有字段名称
    
    # ==================== 筛选数据 ====================
    # 使用布尔索引筛选场景为"数据分析"的行
    # .copy()用于创建副本，避免SettingWithCopy警告
    df_data_analysis = df[df['场景'] == target_scene].copy()
    print(f"\n数据分析场景帖子数量: {len(df_data_analysis)} 条")
    
    # ==================== 输出帖子详情 ====================
    print("\n" + "=" * 100)
    print("数据分析场景帖子详情:")
    print("=" * 100)
    
    # 遍历筛选后的所有数据分析场景帖子
    for idx, row in df_data_analysis.iterrows():
        # 输出帖子序号
        print(f"\n【帖子 {idx + 1}】")
        print("-" * 100)
        
        # 输出帖子基本信息
        print(f"TopicID: {row['TopicID']}")  # 帖子唯一标识
        print(f"赛道: {row['赛道']}")  # 所属赛道
        print(f"行业: {row['行业']}")  # 所属行业
        print(f"职业: {row['职业']}")  # 作者职业
        print(f"场景: {row['场景']}")  # 应用场景
        print(f"标题: {row['标题']}")  # 帖子标题
        print(f"帖子链接: {row['帖子链接']}")  # 帖子URL
        print(f"作者: {row['作者']}")  # 作者名称
        
        # 输出作品简介，超过200字符则截断并添加省略号
        intro = str(row['作品简介'])
        if len(intro) > 200:
            print(f"作品简介: {intro[:200]}...")
        else:
            print(f"作品简介: {intro}")
        
        # 输出作品亮点，超过300字符则截断并添加省略号
        highlight = str(row['作品亮点'])
        if len(highlight) > 300:
            print(f"作品亮点: {highlight[:300]}...")
        else:
            print(f"作品亮点: {highlight}")
        
        # 输出互动数据
        print(f"浏览量: {row['浏览量']}")  # 帖子浏览次数
        print(f"回复数: {row['回复数']}")  # 评论/回复数量
        print(f"投票数: {row['投票数']}")  # 投票数量
        print(f"标签: {row['标签']}")  # 帖子标签
        print(f"点赞数: {row['点赞数']}")  # 点赞数量
        
        # 输出时间信息
        print(f"发布时间: {row['发布时间']}")  # 帖子发布时间
        print(f"最后回复时间: {row['最后回复时间']}")  # 最后回复时间
        print(f"是否置顶: {row['是否置顶']}")  # 置顶状态
        
        # 输出摘要，超过300字符则截断并添加省略号
        summary = str(row['摘要'])
        if len(summary) > 300:
            print(f"摘要: {summary[:300]}...")
        else:
            print(f"摘要: {summary}")
    
    # ==================== 保存筛选结果 ====================
    # 将筛选结果保存到新的Excel文件，不包含行索引
    df_data_analysis.to_excel(output_file, index=False)
    print("\n" + "=" * 100)
    print(f"筛选结果已保存到: {output_file}")
    print("=" * 100)
    
    # ==================== 输出统计信息 ====================
    print("\n统计信息:")
    print(f"- 数据分析场景帖子总数: {len(df_data_analysis)}")
    print(f"- 总浏览量: {df_data_analysis['浏览量'].sum()}")  # 所有帖子浏览量之和
    print(f"- 总回复数: {df_data_analysis['回复数'].sum()}")  # 所有帖子回复数之和
    print(f"- 总投票数: {df_data_analysis['投票数'].sum()}")  # 所有帖子投票数之和
    print(f"- 总点赞数: {df_data_analysis['点赞数'].sum()}")  # 所有帖子点赞数之和
    
    # 输出分类统计
    print(f"- 赛道分布:\n{df_data_analysis['赛道'].value_counts()}")  # 按赛道统计数量
    print(f"- 行业分布:\n{df_data_analysis['行业'].value_counts()}")  # 按行业统计数量
    print(f"- 职业分布:\n{df_data_analysis['职业'].value_counts()}")  # 按职业统计数量


if __name__ == '__main__':
    # 程序入口点，执行主函数
    main()
