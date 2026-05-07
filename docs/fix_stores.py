import os

os.chdir('e:/dev/trae_projects/DAToolkit/frontend')

# Create auth store
auth_content = '''import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref(null)
  const accessToken = ref(localStorage.getItem('accessToken') || null)
  const refreshToken = ref(localStorage.getItem('refreshToken') || null)

  const isAuthenticated = computed(() => !!accessToken.value && !!user.value)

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

  const register = async (userData) => {
    const response = await api.auth.register(userData)
    return response
  }

  const logout = () => {
    user.value = null
    accessToken.value = null
    refreshToken.value = null
    localStorage.removeItem('accessToken')
    localStorage.removeItem('refreshToken')
  }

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

with open('src/stores/auth.js', 'w', encoding='utf-8') as f:
    f.write(auth_content)

print('src/stores/auth.js created!')

# Create projects store
projects_content = '''import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api'

export const useProjectsStore = defineStore('projects', () => {
  const projects = ref([])
  const selectedProject = ref(null)

  const loadProjects = async () => {
    const response = await api.projects.list()
    if (response.success && response.data) {
      projects.value = response.data.items || []
    }
  }

  const createProject = async (data) => {
    const response = await api.projects.create(data)
    if (response.success) {
      projects.value.unshift(response.data)
      selectedProject.value = response.data
    }
    return response
  }

  const selectProject = (project) => {
    selectedProject.value = project
  }

  const deleteProject = async (id) => {
    const response = await api.projects.delete(id)
    if (response.success) {
      projects.value = projects.value.filter(p => p.id !== id)
      if (selectedProject.value?.id === id) {
        selectedProject.value = projects.value[0] || null
      }
    }
    return response
  }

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

with open('src/stores/projects.js', 'w', encoding='utf-8') as f:
    f.write(projects_content)

print('src/stores/projects.js created!')

# Create datasets store
datasets_content = '''import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api'

export const useDatasetsStore = defineStore('datasets', () => {
  const datasets = ref([])
  const selectedDataset = ref(null)

  const loadDatasets = async (projectId) => {
    const response = await api.datasets.list({ project_id: projectId })
    if (response.success && response.data) {
      datasets.value = response.data.items || []
    }
  }

  const uploadDataset = async (file, projectId, name, description) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('project_id', projectId)
    if (name) formData.append('name', name)
    if (description) formData.append('description', description)

    const response = await api.datasets.upload(formData)
    if (response.success) {
      datasets.value.unshift(response.data)
    }
    return response
  }

  const selectDataset = (dataset) => {
    selectedDataset.value = dataset
  }

  const deleteDataset = async (id) => {
    const response = await api.datasets.delete(id)
    if (response.success) {
      datasets.value = datasets.value.filter(d => d.id !== id)
      if (selectedDataset.value?.id === id) {
        selectedDataset.value = datasets.value[0] || null
      }
    }
    return response
  }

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

with open('src/stores/datasets.js', 'w', encoding='utf-8') as f:
    f.write(datasets_content)

print('src/stores/datasets.js created!')
print('All stores created!')