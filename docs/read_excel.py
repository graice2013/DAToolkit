"""
Excel文件读取与转换工具模块

本模块用于读取Excel文件中的所有工作表(sheet)，并将数据转换为JSON格式保存。
主要功能包括：
1. 读取Excel文件并列出所有工作表
2. 读取每个工作表的数据并显示基本信息
3. 将Excel数据转换为JSON格式并保存到文件

依赖库：
    - pandas: 用于读取Excel文件和处理数据
    - json: 用于将数据转换为JSON格式

使用方法：
    直接运行脚本: python read_excel.py
    确保Excel文件 'SOLO挑战赛作品集_数据表_总表.xlsx' 存在于同一目录下
"""

import pandas as pd  # 数据处理库，用于读取Excel文件
import json          # JSON处理库，用于数据序列化

# ==================== 配置区域 ====================
# 定义要读取的Excel文件名
EXCEL_FILE = 'SOLO挑战赛作品集_数据表_总表.xlsx'
# 定义输出的JSON文件名
OUTPUT_JSON_FILE = 'excel_data.json'


def read_excel_sheets(file_path: str) -> dict:
    """
    读取Excel文件中的所有工作表，并将数据转换为字典格式
    
    参数:
        file_path (str): Excel文件的路径
        
    返回值:
        dict: 包含所有工作表数据的字典
              键为工作表名称，值为包含列名和数据记录的字典
              
    示例返回值结构:
        {
            'Sheet1': {
                'columns': ['列A', '列B', '列C'],
                'data': [
                    {'列A': 值1, '列B': 值2, '列C': 值3},
                    ...
                ]
            },
            ...
        }
    """
    # 存储所有工作表数据的字典
    all_data = {}
    
    # 使用pandas的ExcelFile类读取Excel文件
    # 这样可以先获取所有工作表名称，而不需要一次性读取所有数据
    xl = pd.ExcelFile(file_path)
    
    # 打印文件包含的工作表数量
    print(f"\n文件包含 {len(xl.sheet_names)} 个工作表:")
    
    # 遍历并打印所有工作表名称（带序号）
    for i, sheet_name in enumerate(xl.sheet_names, 1):
        print(f"  {i}. {sheet_name}")
    
    # 遍历每个工作表，读取数据
    for sheet_name in xl.sheet_names:
        # 读取当前工作表的数据到DataFrame
        # sheet_name参数指定要读取的工作表名称
        df = pd.read_excel(file_path, sheet_name=sheet_name)
        
        # 打印当前工作表的基本信息
        print(f"\n=== 工作表: {sheet_name} ===")
        print(f"  数据形状: {df.shape}")  # shape返回(行数, 列数)的元组
        print(f"  列名: {df.columns.tolist()}")  # 将列名索引转换为列表
        print(f"\n  前10行数据:")
        # head(10)获取前10行数据，to_string()将DataFrame转换为字符串格式输出
        print(df.head(10).to_string())
        
        # 将当前工作表的数据保存到字典中
        # columns: 列名列表
        # data: 将DataFrame转换为记录列表（每行一个字典）
        all_data[sheet_name] = {
            'columns': df.columns.tolist(),  # 获取列名并转换为列表
            'data': df.to_dict(orient='records')  # orient='records'表示每行转换为一个字典
        }
    
    return all_data


def save_to_json(data: dict, output_file: str) -> None:
    """
    将数据保存为JSON文件
    
    参数:
        data (dict): 要保存的数据字典
        output_file (str): 输出JSON文件的路径
        
    返回值:
        None: 无返回值，数据直接写入文件
        
    注意:
        - 使用UTF-8编码以支持中文
        - ensure_ascii=False确保中文字符正常显示而非转义
        - indent=2使JSON文件格式化，便于阅读
    """
    # 打开文件进行写入操作
    # encoding='utf-8': 使用UTF-8编码，支持中文
    # 'w'模式: 写入模式，如果文件存在则覆盖
    with open(output_file, 'w', encoding='utf-8') as f:
        # json.dump将Python对象序列化为JSON格式并写入文件
        # ensure_ascii=False: 禁用ASCII转义，确保中文正常显示
        # indent=2: 使用2个空格作为缩进，使JSON文件格式化
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    # 提示用户数据已保存
    print(f"\n数据已成功保存到 {output_file}")


def main() -> None:
    """
    主函数：程序入口点
    
    执行流程:
        1. 打印开始读取的提示信息
        2. 读取Excel文件中的所有工作表
        3. 将数据保存为JSON文件
        
    返回值:
        None
    """
    # 步骤1: 打印开始读取的提示信息
    print("正在读取Excel文件...")
    
    # 步骤2: 读取Excel文件中的所有工作表数据
    # 调用read_excel_sheets函数，传入Excel文件路径
    all_data = read_excel_sheets(EXCEL_FILE)
    
    # 步骤3: 将读取的数据保存为JSON文件
    # 调用save_to_json函数，传入数据和输出文件路径
    save_to_json(all_data, OUTPUT_JSON_FILE)


# ==================== 程序入口 ====================
# 当脚本直接运行时（而非被导入时），执行main函数
# 这是Python的标准做法，确保模块被导入时不会自动执行代码
if __name__ == '__main__':
    main()
