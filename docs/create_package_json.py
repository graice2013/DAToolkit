"""
模块说明：
该脚本用于创建 DataMind 前端项目的 package.json 配置文件。

功能：
1. 切换工作目录到前端项目文件夹
2. 定义 package.json 的配置内容
3. 将配置写入 package.json 文件

用途：
- 初始化前端项目的 npm 配置
- 定义项目依赖和脚本命令
- 配置 Vue 3 + Vite 开发环境

作者：DataMind Team
"""

import os

# 切换工作目录到前端项目文件夹
# 确保 package.json 文件被创建在正确的位置
os.chdir('e:/dev/trae_projects/DAToolkit/frontend')

# 定义 package.json 文件的内容
# 包含项目名称、版本、描述、脚本命令、依赖项等信息
content = '''{
  "name": "datamind-frontend",
  "version": "1.0.0",
  "description": "DataMind Intelligent Data Analysis Platform Frontend",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "vue": "^3.4.21",
    "element-plus": "^2.6.1",
    "echarts": "^5.5.0",
    "axios": "^1.6.8",
    "pinia": "^2.1.7"
  },
  "devDependencies": {
    "@vitejs/plugin-vue": "^5.0.4",
    "vite": "^5.2.8"
  }
}
'''

# 以 UTF-8 编码写入 package.json 文件
# 'w' 模式表示写入（如果文件存在则覆盖）
with open('package.json', 'w', encoding='utf-8') as f:
    f.write(content)

# 输出成功提示信息
print('package.json created successfully!')
print('Now run: npm install && npm run dev')
