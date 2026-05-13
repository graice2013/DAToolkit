#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
模块说明：DataMind 前端 Pinia Store 生成脚本

本脚本用于自动生成 DataMind 项目前端所需的 Pinia 状态管理 Store 文件。
包括以下三个核心 Store：
    - auth.js: 用户认证状态管理（登录、注册、登出、Token 刷新等）
    - projects.js: 项目管理状态管理（项目列表、创建、删除等）
    - datasets.js: 数据集管理状态管理（数据集列表、上传、删除等）

使用说明：
    直接运行此脚本即可在指定目录下生成/覆盖对应的 Store 文件

作者：DataMind Team
创建日期：2025-05-11
"""

import os

# 切换工作目录到前端项目根目录
os.chdir('e:/dev/trae_projects/DAToolkit/frontend')

# ==================== 创建认证 Store ====================
# auth_content 定义了用户认证相关的 Pinia Store 代码
# 包含用户登录状态、Token 管理、用户信息等功能
auth_content = '''import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api'

/**
 * 用户认证状态管理 Store
 * 
 * 功能说明：
 * - 管理用户登录状态（登录、注册、登出）
 * - 管理访问令牌（accessToken）和刷新令牌（refreshToken）
 * - 提供认证状态检查和 Token 刷新功能
 * - 使用 localStorage 持久化存储 Token
 */
export const useAuthStore = defineStore('auth', () => {
  // ==================== 响应式状态 ====================
  const user = ref(null)  // 当前登录用户信息
  const accessToken = ref(localStorage.getItem('accessToken') || null)  // 访问令牌
  const refreshToken = ref(localStorage.getItem('refreshToken') || null)  // 刷新令牌

  // ==================== 计算属性 ====================
  /**
   * 计算属性：判断用户是否已认证
   * @returns {boolean} - 当 accessToken 和 user 都存在时返回 true
   */
  const isAuthenticated = computed(() => !!accessToken.value && !!user.value)

  // ==================== 操作方法 ====================
  
  /**
   * 用户登录
   * 
   * @param {string} username - 用户名
   * @param {string} password - 密码
   * @returns {Promise<Object>} - 返回登录响应结果
   * 
   * 功能说明：
   * - 调用 API 进行登录验证
   * - 登录成功后保存 Token 和用户信息到状态及 localStorage
   */
  const login = async (username, password) => {
    const response = await api.auth.login({ username, password })
    if (response.success && response.data) {
      accessToken.value = response.data.access_token
      refreshToken.value = response.data.refresh_token
      user.value = response.data.user
      localStorage.setItem('accessToken', accessToken.value)
      localStorage.setItem('refreshToken', refreshToken.value)
    }
    return response
  }

  /**
   * 用户注册
   * 
   * @param {Object} userData - 用户注册数据（包含用户名、密码等信息）
   * @returns {Promise<Object>} - 返回注册响应结果
   */
  const register = async (userData) => {
    const response = await api.auth.register(userData)
    return response
  }

  /**
   * 用户登出
   * 
   * 功能说明：
   * - 清空用户状态和 Token
   * - 清除 localStorage 中的 Token 存储
   */
  const logout = () => {
    user.value = null
    accessToken.value = null
    refreshToken.value = null
    localStorage.removeItem('accessToken')
    localStorage.removeItem('refreshToken')
  }

  /**
   * 检查认证状态
   * 
   * @returns {Promise<boolean>} - 返回是否认证成功
   * 
   * 功能说明：
   * - 验证当前 Token 是否有效
   * - 如果验证失败则自动执行登出操作
   */
  const checkAuth = async () => {
    if (!accessToken.value) return false
    try {
      const response = await api.auth.me()
      if (response.success) {
        user.value = response.data
        return true
      }
    } catch {
      logout()
    }
    return false
  }

  /**
   * 刷新访问令牌
   * 
   * @returns {Promise<boolean>} - 返回刷新是否成功
   * 
   * 功能说明：
   * - 使用 refreshToken 获取新的 accessToken
   * - 刷新成功后更新状态和 localStorage
   * - 刷新失败则执行登出操作
   */
  const refreshTokenAction = async () => {
    if (!refreshToken.value) return false
    try {
      const response = await api.auth.refresh({ refresh_token: refreshToken.value })
      if (response.success) {
        accessToken.value = response.data.access_token
        localStorage.setItem('accessToken', accessToken.value)
        return true
      }
    } catch {
      logout()
    }
    return false
  }

  // ==================== 导出状态和方法 ====================
  return {
    user,
    accessToken,
    refreshToken,
    isAuthenticated,
    login,
    register,
    logout,
    checkAuth,
    refreshTokenAction
  }
})
'''

# 将 auth_content 写入到 src/stores/auth.js 文件
with open('src/stores/auth.js', 'w', encoding='utf-8') as f:
    f.write(auth_content)

print('src/stores/auth.js created!')

# ==================== 创建项目 Store ====================
# projects_content 定义了项目管理相关的 Pinia Store 代码
# 包含项目列表管理、项目创建、删除等功能
projects_content = '''import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api'

/**
 * 项目管理状态管理 Store
 * 
 * 功能说明：
 * - 管理项目列表数据
 * - 管理当前选中的项目
 * - 提供项目的增删查功能
 */
export const useProjectsStore = defineStore('projects', () => {
  // ==================== 响应式状态 ====================
  const projects = ref([])  // 项目列表数组
  const selectedProject = ref(null)  // 当前选中的项目

  // ==================== 操作方法 ====================
  
  /**
   * 加载项目列表
   * 
   * @returns {Promise<void>}
   * 
   * 功能说明：
   * - 调用 API 获取项目列表
   * - 将获取的数据赋值给 projects 状态
   */
  const loadProjects = async () => {
    const response = await api.projects.list()
    if (response.success && response.data) {
      projects.value = response.data.items || []
    }
  }

  /**
   * 创建新项目
   * 
   * @param {Object} data - 项目创建数据（包含项目名称、描述等）
   * @returns {Promise<Object>} - 返回创建响应结果
   * 
   * 功能说明：
   * - 调用 API 创建新项目
   * - 创建成功后将新项目添加到列表开头
   * - 自动选中新创建的项目
   */
  const createProject = async (data) => {
    const response = await api.projects.create(data)
    if (response.success) {
      projects.value.unshift(response.data)
      selectedProject.value = response.data
    }
    return response
  }

  /**
   * 选择项目
   * 
   * @param {Object} project - 要选中的项目对象
   */
  const selectProject = (project) => {
    selectedProject.value = project
  }

  /**
   * 删除项目
   * 
   * @param {string|number} id - 要删除的项目 ID
   * @returns {Promise<Object>} - 返回删除响应结果
   * 
   * 功能说明：
   * - 调用 API 删除指定项目
   * - 删除成功后从列表中移除该项目
   * - 如果删除的是当前选中项目，则自动选择列表中的第一个项目
   */
  const deleteProject = async (id) => {
    const response = await api.projects.delete(id)
    if (response.success) {
      // 从项目列表中过滤掉已删除的项目
      projects.value = projects.value.filter(p => p.id !== id)
      // 如果删除的是当前选中项目，则选择列表中的第一个项目或置空
      if (selectedProject.value?.id === id) {
        selectedProject.value = projects.value[0] || null
      }
    }
    return response
  }

  // ==================== 导出状态和方法 ====================
  return {
    projects,
    selectedProject,
    loadProjects,
    createProject,
    selectProject,
    deleteProject
  }
})
'''

# 将 projects_content 写入到 src/stores/projects.js 文件
with open('src/stores/projects.js', 'w', encoding='utf-8') as f:
    f.write(projects_content)

print('src/stores/projects.js created!')

# ==================== 创建数据集 Store ====================
# datasets_content 定义了数据集管理相关的 Pinia Store 代码
# 包含数据集列表管理、上传、删除等功能
datasets_content = '''import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api'

/**
 * 数据集管理状态管理 Store
 * 
 * 功能说明：
 * - 管理数据集列表数据
 * - 管理当前选中的数据集
 * - 提供数据集的上传、删除、查询功能
 */
export const useDatasetsStore = defineStore('datasets', () => {
  // ==================== 响应式状态 ====================
  const datasets = ref([])  // 数据集列表数组
  const selectedDataset = ref(null)  // 当前选中的数据集

  // ==================== 操作方法 ====================
  
  /**
   * 加载数据集列表
   * 
   * @param {string|number} projectId - 项目 ID，用于筛选属于该项目的数据集
   * @returns {Promise<void>}
   * 
   * 功能说明：
   * - 调用 API 获取指定项目下的数据集列表
   * - 将获取的数据赋值给 datasets 状态
   */
  const loadDatasets = async (projectId) => {
    const response = await api.datasets.list({ project_id: projectId })
    if (response.success && response.data) {
      datasets.value = response.data.items || []
    }
  }

  /**
   * 上传数据集
   * 
   * @param {File} file - 要上传的文件对象
   * @param {string|number} projectId - 所属项目 ID
   * @param {string} name - 数据集名称（可选）
   * @param {string} description - 数据集描述（可选）
   * @returns {Promise<Object>} - 返回上传响应结果
   * 
   * 功能说明：
   * - 构建 FormData 表单数据
   * - 调用 API 上传数据集文件
   * - 上传成功后将新数据集添加到列表开头
   */
  const uploadDataset = async (file, projectId, name, description) => {
    // 创建 FormData 对象用于文件上传
    const formData = new FormData()
    formData.append('file', file)
    formData.append('project_id', projectId)
    // 可选参数：名称和描述
    if (name) formData.append('name', name)
    if (description) formData.append('description', description)

    const response = await api.datasets.upload(formData)
    if (response.success) {
      datasets.value.unshift(response.data)
    }
    return response
  }

  /**
   * 选择数据集
   * 
   * @param {Object} dataset - 要选中的数据集对象
   */
  const selectDataset = (dataset) => {
    selectedDataset.value = dataset
  }

  /**
   * 删除数据集
   * 
   * @param {string|number} id - 要删除的数据集 ID
   * @returns {Promise<Object>} - 返回删除响应结果
   * 
   * 功能说明：
   * - 调用 API 删除指定数据集
   * - 删除成功后从列表中移除该数据集
   * - 如果删除的是当前选中数据集，则自动选择列表中的第一个数据集
   */
  const deleteDataset = async (id) => {
    const response = await api.datasets.delete(id)
    if (response.success) {
      // 从数据集列表中过滤掉已删除的数据集
      datasets.value = datasets.value.filter(d => d.id !== id)
      // 如果删除的是当前选中数据集，则选择列表中的第一个数据集或置空
      if (selectedDataset.value?.id === id) {
        selectedDataset.value = datasets.value[0] || null
      }
    }
    return response
  }

  // ==================== 导出状态和方法 ====================
  return {
    datasets,
    selectedDataset,
    loadDatasets,
    uploadDataset,
    selectDataset,
    deleteDataset
  }
})
'''

# 将 datasets_content 写入到 src/stores/datasets.js 文件
with open('src/stores/datasets.js', 'w', encoding='utf-8') as f:
    f.write(datasets_content)

print('src/stores/datasets.js created!')
print('All stores created!')
