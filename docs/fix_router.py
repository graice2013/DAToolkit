#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
模块名称: fix_router.py
模块功能: 用于生成 Vue Router 配置文件 (src/router/index.js) 的脚本

功能说明:
    该脚本用于创建一个 Vue.js 项目的路由配置文件，定义了应用的所有路由规则，
    包括路由守卫（导航守卫）用于实现登录验证功能。

使用场景:
    当需要重新生成或修复路由配置文件时运行此脚本。

作者: DataMind Team
创建日期: 2025-05-11
"""

import os  # 导入操作系统模块，用于文件路径操作和目录切换

# 切换工作目录到前端项目根目录
# 这是为了确保文件写入路径相对于前端项目结构是正确的
os.chdir('e:/dev/trae_projects/DAToolkit/frontend')

# 定义 Vue Router 配置文件的内容
# 这是一个多行字符串，包含完整的 Vue Router 配置代码
router_content = '''import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

// 定义路由配置数组
// 每个路由对象包含以下属性：
// - path: 路由路径
// - name: 路由名称（用于编程式导航）
// - component: 对应的路由组件（使用动态导入实现懒加载）
const routes = [
  {
    path: '/',  // 根路径，对应布局组件
    name: 'Layout',
    component: () => import('@/components/Layout.vue'),  // 动态导入布局组件
    children: [
      // 子路由配置，这些页面都会显示在 Layout 组件的 <router-view> 中
      { path: '', name: 'Welcome', component: () => import('@/views/Welcome.vue') },           // 首页/欢迎页
      { path: 'import', name: 'DataImport', component: () => import('@/views/DataImport.vue') }, // 数据导入页面
      { path: 'analysis', name: 'Analysis', component: () => import('@/views/Analysis.vue') },   // 数据分析页面
      { path: 'visualization', name: 'Visualization', component: () => import('@/views/Visualization.vue') }, // 数据可视化页面
      { path: 'report', name: 'Report', component: () => import('@/views/Report.vue') },         // 报告生成页面
      { path: 'assistant', name: 'Assistant', component: () => import('@/views/Assistant.vue') }, // AI助手页面
      { path: 'projects', name: 'Projects', component: () => import('@/views/Projects.vue') },   // 项目管理页面
    ]
  },
  {
    path: '/login',  // 登录页面路径
    name: 'Login',
    component: () => import('@/views/Login.vue')  // 动态导入登录组件
  },
  {
    path: '/register',  // 注册页面路径
    name: 'Register',
    component: () => import('@/views/Register.vue')  // 动态导入注册组件
  }
]

// 创建路由实例
// 使用 createWebHistory 创建基于 HTML5 History API 的路由模式
const router = createRouter({
  history: createWebHistory(),  // 创建历史记录实例
  routes  // 传入路由配置数组
})

// 全局前置守卫（路由导航守卫）
// 在每次路由跳转前执行，用于实现登录权限验证
// 参数说明:
//   - to: 即将要进入的目标路由对象
//   - from: 当前导航正要离开的路由对象
//   - next: 必须调用该方法来 resolve 这个钩子
router.beforeEach((to, from, next) => {
  // 获取认证状态管理器实例
  const authStore = useAuthStore()
  
  // 权限验证逻辑：
  // 如果目标页面不是登录页或注册页，且用户未登录，则重定向到登录页
  // 否则正常放行
  if (to.name !== 'Login' && to.name !== 'Register' && !authStore.isAuthenticated) {
    next({ name: 'Login' })  // 重定向到登录页面
  } else {
    next()  // 继续导航到目标页面
  }
})

// 导出路由实例，供 main.js 或 app.js 引入使用
export default router
'''

# 打开（或创建）路由配置文件并写入内容
# 使用 'w' 模式表示写入（会覆盖原有内容）
# encoding='utf-8' 确保支持中文等特殊字符
with open('src/router/index.js', 'w', encoding='utf-8') as f:
    f.write(router_content)  # 将路由配置内容写入文件

# 输出成功提示信息
print('src/router/index.js created!')
