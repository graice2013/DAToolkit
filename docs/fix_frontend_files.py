import os

os.chdir('e:/dev/trae_projects/DAToolkit/frontend')

# Create index.html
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

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(index_content)

print('index.html created!')

# Create main.js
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

with open('src/main.js', 'w', encoding='utf-8') as f:
    f.write(main_content)

print('src/main.js created!')

# Create App.vue
app_content = '''<template>
  <router-view />
</template>

<script setup>
</script>
'''

with open('src/App.vue', 'w', encoding='utf-8') as f:
    f.write(app_content)

print('src/App.vue created!')
print('All files created!')