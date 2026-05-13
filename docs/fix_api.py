"""
API配置文件生成脚本

本脚本用于生成前端API客户端配置文件 (src/api/index.js)。
该文件使用axios库封装了与后端API的所有交互，包括：
- 请求/响应拦截器（用于认证和错误处理）
- 自动Token刷新机制
- 各模块API接口封装（认证、项目、数据集、分析、聊天）

使用方法：
    python fix_api.py

执行后会在 frontend/src/api/ 目录下生成 index.js 文件
"""

import os

# 切换工作目录到前端项目根目录
os.chdir('e:/dev/trae_projects/DAToolkit/frontend')

# API客户端代码内容
api_content = '''import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

// API基础URL配置
const BASE_URL = 'http://localhost:8000/api'

// 创建axios实例，配置基础URL和超时时间
const instance = axios.create({
  baseURL: BASE_URL,
  timeout: 30000  // 请求超时时间：30秒
})

/**
 * 请求拦截器
 * 功能：在发送请求前自动添加认证Token到请求头
 * 
 * @param {Object} config - axios请求配置对象
 * @returns {Object} 修改后的请求配置
 */
instance.interceptors.request.use(
  (config) => {
    // 获取认证状态管理器
    const authStore = useAuthStore()
    // 如果存在访问令牌，添加到请求头
    if (authStore.accessToken) {
      config.headers.Authorization = `Bearer ${authStore.accessToken}`
    }
    return config
  },
  // 请求错误处理
  (error) => {
    return Promise.reject(error)
  }
)

/**
 * 响应拦截器
 * 功能：
 * 1. 直接返回响应数据（response.data）
 * 2. 处理401未授权错误，自动刷新Token并重试请求
 * 
 * @param {Object} response - axios响应对象
 * @returns {Object} 响应数据
 * 
 * @param {Object} error - 错误对象
 * @returns {Promise} 重试请求或拒绝Promise
 */
instance.interceptors.response.use(
  // 成功响应：直接返回数据
  (response) => response.data,
  // 错误响应处理
  async (error) => {
    // 保存原始请求配置
    const originalRequest = error.config
    const authStore = useAuthStore()

    // 判断是否为401未授权错误且未重试过
    if (error.response?.status === 401 && !originalRequest._retry) {
      // 标记已重试，防止无限循环
      originalRequest._retry = true
      // 尝试刷新Token
      const success = await authStore.refreshTokenAction()
      if (success) {
        // 刷新成功，更新请求头并重试原请求
        originalRequest.headers.Authorization = `Bearer ${authStore.accessToken}`
        return instance(originalRequest)
      }
    }
    // 其他错误或刷新失败，返回错误
    return Promise.reject(error)
  }
)

/**
 * API接口封装对象
 * 按模块组织所有后端API调用方法
 */
export default {
  /**
   * 认证模块API
   */
  auth: {
    // 用户登录
    login: (data) => instance.post('/auth/login', data),
    // 用户注册
    register: (data) => instance.post('/auth/register', data),
    // 刷新访问令牌
    refresh: (data) => instance.post('/auth/refresh', data),
    // 获取当前用户信息
    me: () => instance.get('/auth/me')
  },
  
  /**
   * 项目管理模块API
   */
  projects: {
    // 获取项目列表
    list: (params) => instance.get('/projects', { params }),
    // 创建新项目
    create: (data) => instance.post('/projects', data),
    // 获取单个项目详情
    get: (id) => instance.get(`/projects/${id}`),
    // 更新项目信息
    update: (id, data) => instance.put(`/projects/${id}`, data),
    // 删除项目
    delete: (id) => instance.delete(`/projects/${id}`)
  },
  
  /**
   * 数据集管理模块API
   */
  datasets: {
    // 获取数据集列表
    list: (params) => instance.get('/datasets', { params }),
    // 上传数据集文件
    upload: (formData) => instance.post('/datasets/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    }),
    // 获取单个数据集详情
    get: (id) => instance.get(`/datasets/${id}`),
    // 预览数据集内容
    preview: (id, params) => instance.get(`/datasets/${id}/preview`, { params }),
    // 删除数据集
    delete: (id) => instance.delete(`/datasets/${id}`)
  },
  
  /**
   * 数据分析模块API
   */
  analysis: {
    // 获取分析任务列表
    list: (params) => instance.get('/analysis', { params }),
    // 创建新分析任务
    create: (data) => instance.post('/analysis', data),
    // 获取单个分析任务详情
    get: (id) => instance.get(`/analysis/${id}`),
    // 执行分析任务
    execute: (id) => instance.post(`/analysis/${id}/execute`),
    // 删除分析任务
    delete: (id) => instance.delete(`/analysis/${id}`)
  },
  
  /**
   * 智能聊天模块API
   */
  chat: {
    // 获取对话列表
    conversations: (params) => instance.get('/chat/conversations', { params }),
    // 创建新对话
    createConversation: (data) => instance.post('/chat/conversations', data),
    // 获取单个对话详情
    getConversation: (id, params) => instance.get(`/chat/conversations/${id}`, { params }),
    // 发送消息
    sendMessage: (data) => instance.post('/chat/messages', data),
    // 删除对话
    deleteConversation: (id) => instance.delete(`/chat/conversations/${id}`)
  }
}
'''

# 将API配置文件写入指定路径
with open('src/api/index.js', 'w', encoding='utf-8') as f:
    f.write(api_content)

# 输出完成提示
print('src/api/index.js created!')
