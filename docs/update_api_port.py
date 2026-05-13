#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模块说明：API配置文件生成脚本

本脚本用于生成前端项目的API配置文件（src/api/index.js）。
该配置文件定义了与后端API交互的axios实例，包括：
- 基础URL配置（端口8001）
- 请求/响应拦截器（用于身份认证和token刷新）
- 各模块的API接口封装（auth、projects、datasets、analysis、chat）

使用方法：
    直接运行此脚本即可生成/更新前端API配置文件
    python update_api_port.py

作者：DataMind Team
创建日期：2024
"""

import os

# 切换工作目录到前端项目根目录
# 确保文件写入到正确的位置
os.chdir('e:/dev/trae_projects/DAToolkit/frontend')

# API配置文件内容模板
# 这是一个JavaScript/TypeScript代码字符串，将被写入到前端项目中
api_content = '''import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

// API基础URL配置，指向后端服务地址
const BASE_URL = 'http://localhost:8001/api'

// 创建axios实例，配置基础URL和超时时间
const instance = axios.create({
  baseURL: BASE_URL,
  timeout: 30000  // 30秒超时
})

// 请求拦截器：在发送请求前自动添加认证token
instance.interceptors.request.use(
  (config) => {
    // 获取认证状态管理器
    const authStore = useAuthStore()
    // 如果存在accessToken，添加到请求头中
    if (authStore.accessToken) {
      config.headers.Authorization = `Bearer ${authStore.accessToken}`
    }
    return config
  },
  (error) => {
    // 请求错误处理
    return Promise.reject(error)
  }
)

// 响应拦截器：处理响应数据，自动刷新token
instance.interceptors.response.use(
  // 成功响应：直接返回响应数据
  (response) => response.data,
  // 错误响应处理
  async (error) => {
    // 保存原始请求配置
    const originalRequest = error.config
    const authStore = useAuthStore()

    // 处理401未授权错误：尝试自动刷新token
    // 条件：状态码为401且该请求未重试过
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true  // 标记为重试请求，防止无限循环
      // 调用刷新token方法
      const success = await authStore.refreshTokenAction()
      if (success) {
        // 刷新成功，更新请求头并重试原请求
        originalRequest.headers.Authorization = `Bearer ${authStore.accessToken}`
        return instance(originalRequest)
      }
    }
    // 其他错误或刷新失败，返回错误信息
    return Promise.reject(error)
  }
)

// 导出API接口对象，按模块组织
export default {
  // 认证相关接口
  auth: {
    login: (data) => instance.post('/auth/login', data),
    register: (data) => instance.post('/auth/register', data),
    refresh: (data) => instance.post('/auth/refresh', data),
    me: () => instance.get('/auth/me')
  },
  // 项目管理相关接口
  projects: {
    list: (params) => instance.get('/projects', { params }),
    create: (data) => instance.post('/projects', data),
    get: (id) => instance.get(`/projects/${id}`),
    update: (id, data) => instance.put(`/projects/${id}`, data),
    delete: (id) => instance.delete(`/projects/${id}`)
  },
  // 数据集管理相关接口
  datasets: {
    list: (params) => instance.get('/datasets', { params }),
    upload: (formData) => instance.post('/datasets/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    }),
    get: (id) => instance.get(`/datasets/${id}`),
    preview: (id, params) => instance.get(`/datasets/${id}/preview`, { params }),
    delete: (id) => instance.delete(`/datasets/${id}`)
  },
  // 数据分析相关接口
  analysis: {
    list: (params) => instance.get('/analysis', { params }),
    create: (data) => instance.post('/analysis', data),
    get: (id) => instance.get(`/analysis/${id}`),
    execute: (id) => instance.post(`/analysis/${id}/execute`),
    delete: (id) => instance.delete(`/analysis/${id}`)
  },
  // 聊天对话相关接口
  chat: {
    conversations: (params) => instance.get('/chat/conversations', { params }),
    createConversation: (data) => instance.post('/chat/conversations', data),
    getConversation: (id, params) => instance.get(`/chat/conversations/${id}`, { params }),
    sendMessage: (data) => instance.post('/chat/messages', data),
    deleteConversation: (id) => instance.delete(`/chat/conversations/${id}`)
  }
}
'''

# 将API配置内容写入到前端项目的src/api/index.js文件
# 使用UTF-8编码确保中文字符正确写入
with open('src/api/index.js', 'w', encoding='utf-8') as f:
    f.write(api_content)

# 输出成功提示信息
print('API config updated to port 8001!')
