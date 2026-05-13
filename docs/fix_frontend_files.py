"""
前端文件生成脚本

功能说明:
    该脚本用于自动生成DataMind项目前端开发所需的基础文件，包括：
    - index.html: 应用的入口HTML文件
    - src/main.js: Vue应用的入口JavaScript文件
    - src/App.vue: Vue应用的根组件文件

使用方法:
    直接运行该脚本即可在指定目录下生成所需文件
    python fix_frontend_files.py

注意事项:
    1. 脚本会将工作目录切换到 e:/dev/trae_projects/DAToolkit/frontend
    2. 如果目标文件已存在，将会被覆盖
    3. 请确保目标目录存在，否则可能会报错

作者: DataMind Team
日期: 2026-05-11
"""

import os

# 切换工作目录到前端项目根目录
# 这里使用硬编码路径，确保文件生成在正确的位置
os.chdir('e:/dev/trae_projects/DAToolkit/frontend')

# ==================== 创建 index.html ====================
# 定义HTML文件的内容，这是一个标准的Vue单页应用入口文件
index_content = '''<!DOCTYPE html>
<html lang="zh-CN">
  <head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>DataMind - 智能数据分析平台</title>
  </head>
  <body>
    <div id="app"></div>
    <script type="module" src="/src/main.js"></script>
  </body>
</html>
'''

# 以UTF-8编码写入index.html文件
# encoding='utf-8' 确保中文字符正确写入
with open('index.html', 'w', encoding='utf-8') as f:
    f.write(index_content)

# 输出创建成功的提示信息
print('index.html created!')

# ==================== 创建 main.js ====================
# 定义Vue应用的入口文件内容
# 该文件负责初始化Vue应用、配置状态管理(Pinia)、UI组件库(ElementPlus)和路由
main_content = '''import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import App from './App.vue'
import router from './router'

const app = createApp(App)
const pinia = createPinia()

app.use(pinia)
app.use(ElementPlus)
app.use(router)

app.mount('#app')
'''

# 以UTF-8编码写入src/main.js文件
with open('src/main.js', 'w', encoding='utf-8') as f:
    f.write(main_content)

# 输出创建成功的提示信息
print('src/main.js created!')

# ==================== 创建 App.vue ====================
# 定义Vue根组件的内容
# 该组件仅包含一个路由视图，实际页面内容由路由控制
app_content = '''<template>
  <router-view />
</template>

<script setup>
</script>
'''

# 以UTF-8编码写入src/App.vue文件
with open('src/App.vue', 'w', encoding='utf-8') as f:
    f.write(app_content)

# 输出所有文件创建成功的提示信息
print('src/App.vue created!')
print('All files created!')
