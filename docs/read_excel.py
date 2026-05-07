import pandas as pd
import json

# 读取Excel文件
print("正在读取Excel文件...")
excel_file = 'SOLO挑战赛作品集_数据表_总表.xlsx'

# 读取所有sheet
xl = pd.ExcelFile(excel_file)
print(f"\n文件包含 {len(xl.sheet_names)} 个sheet:")
for i, sheet_name in enumerate(xl.sheet_names, 1):
    print(f"  {i}. {sheet_name}")

# 读取每个sheet并保存到JSON
all_data = {}
for sheet_name in xl.sheet_names:
    df = pd.read_excel(excel_file, sheet_name=sheet_name)
    print(f"\n=== Sheet: {sheet_name} ===")
    print(f"  数据形状: {df.shape}")
    print(f"  列名: {df.columns.tolist()}")
    print(f"\n  前10行数据:")
    print(df.head(10).to_string())
    
    # 保存数据
    all_data[sheet_name] = {
        'columns': df.columns.tolist(),
        'data': df.to_dict(orient='records')
    }

# 保存到JSON文件
with open('excel_data.json', 'w', encoding='utf-8') as f:
    json.dump(all_data, f, ensure_ascii=False, indent=2)
print(f"\n数据已保存到 excel_data.json")
