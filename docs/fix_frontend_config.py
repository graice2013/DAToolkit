"""
前端配置文件修复脚本

本脚本用于修复 DataMind 项目前端开发环境的配置文件，包括：
1. jsconfig.json - JavaScript 项目的配置文件，定义路径别名和编译选项
2. vite.config.js - Vite 构建工具的配置文件，包含插件、路径别名、代理等配置

使用方法：
    直接运行该脚本即可自动修复配置文件
    python fix_frontend_config.py

注意：
    - 该脚本会覆盖现有的 jsconfig.json 和 vite.config.js 文件
    - 运行前请确保已备份重要配置
"""

import os  # 导入操作系统接口模块，用于处理文件路径和目录操作


def fix_jsconfig():
    """
    修复 jsconfig.json 配置文件
    
    功能说明：
        创建或覆盖 jsconfig.json 文件，配置 JavaScript 项目的路径别名和编译选项
    
    参数：
        无
    
    返回值：
        无 - 直接写入文件并打印成功信息
    
    配置说明：
        - baseUrl: 设置基础路径为当前目录
        - paths: 配置路径别名，@/* 映射到 src/* 目录
        - exclude: 排除 node_modules 和 dist 目录
    """
    # 定义 jsconfig.json 的文件内容，使用三引号支持多行字符串
    jsconfig_content = '''{
  "compilerOptions": {
    "baseUrl": ".",
    "paths": {
      "@/*": ["src/*"]
    }
  },
  "exclude": ["node_modules", "dist"]
}
'''
    
    # 以写入模式打开文件，使用 UTF-8 编码以支持中文字符
    with open('jsconfig.json', 'w', encoding='utf-8') as f:
        f.write(jsconfig_content)  # 将配置内容写入文件
    
    # 打印成功信息，提示用户 jsconfig.json 已修复
    print('jsconfig.json fixed!')


def fix_vite_config():
    """
    修复 vite.config.js 配置文件
    
    功能说明：
        创建或覆盖 vite.config.js 文件，配置 Vite 构建工具的各项参数
    
    参数：
        无
    
    返回值：
        无 - 直接写入文件并打印成功信息
    
    配置说明：
        - plugins: 使用 @vitejs/plugin-vue 插件支持 Vue 单文件组件
        - resolve.alias: 配置路径别名 @ 指向 src 目录
        - server.port: 开发服务器端口设置为 5173
        - server.proxy: 配置 API 代理，将 /api 请求转发到后端服务
    """
    # 定义 vite.config.js 的文件内容
    vite_content = '''import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')
    }
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
'''
    
    # 以写入模式打开文件，使用 UTF-8 编码
    with open('vite.config.js', 'w', encoding='utf-8') as f:
        f.write(vite_content)  # 将配置内容写入文件
    
    # 打印成功信息，提示用户 vite.config.js 已修复
    print('vite.config.js fixed!')


def main():
    """
    主函数 - 脚本入口点
    
    功能说明：
        1. 切换工作目录到前端项目目录
        2. 依次修复 jsconfig.json 和 vite.config.js 配置文件
        3. 提示用户运行开发服务器
    
    参数：
        无
    
    返回值：
        无
    """
    # 切换当前工作目录到前端项目目录
    # 这是为了确保配置文件被创建在正确的位置
    os.chdir('e:/dev/trae_projects/DAToolkit/frontend')
    
    # 修复 jsconfig.json 配置文件
    fix_jsconfig()
    
    # 修复 vite.config.js 配置文件
    fix_vite_config()
    
    # 提示用户配置文件修复完成，可以运行开发服务器
    print('Now run: npm run dev')


# 判断当前脚本是否作为主程序运行
# 如果是被导入则不执行 main()，只有直接运行时才执行
if __name__ == '__main__':
    main()
