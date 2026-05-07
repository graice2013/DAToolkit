import os

os.chdir('e:/dev/trae_projects/DAToolkit/frontend')

api_content = '''import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

const BASE_URL = 'http://localhost:8001/api'

const instance = axios.create({
  baseURL: BASE_URL,
  timeout: 30000
})

instance.interceptors.request.use(
  (config) => {
    const authStore = useAuthStore()
    if (authStore.accessToken) {
      config.headers.Authorization = `Bearer ${authStore.accessToken}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

instance.interceptors.response.use(
  (response) => response.data,
  async (error) => {
    const originalRequest = error.config
    const authStore = useAuthStore()

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      const success = await authStore.refreshTokenAction()
      if (success) {
        originalRequest.headers.Authorization = `Bearer ${authStore.accessToken}`
        return instance(originalRequest)
      }
    }
    return Promise.reject(error)
  }
)

export default {
  auth: {
    login: (data) => instance.post('/auth/login', data),
    register: (data) => instance.post('/auth/register', data),
    refresh: (data) => instance.post('/auth/refresh', data),
    me: () => instance.get('/auth/me')
  },
  projects: {
    list: (params) => instance.get('/projects', { params }),
    create: (data) => instance.post('/projects', data),
    get: (id) => instance.get(`/projects/${id}`),
    update: (id, data) => instance.put(`/projects/${id}`, data),
    delete: (id) => instance.delete(`/projects/${id}`)
  },
  datasets: {
    list: (params) => instance.get('/datasets', { params }),
    upload: (formData) => instance.post('/datasets/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    }),
    get: (id) => instance.get(`/datasets/${id}`),
    preview: (id, params) => instance.get(`/datasets/${id}/preview`, { params }),
    delete: (id) => instance.delete(`/datasets/${id}`)
  },
  analysis: {
    list: (params) => instance.get('/analysis', { params }),
    create: (data) => instance.post('/analysis', data),
    get: (id) => instance.get(`/analysis/${id}`),
    execute: (id) => instance.post(`/analysis/${id}/execute`),
    delete: (id) => instance.delete(`/analysis/${id}`)
  },
  chat: {
    conversations: (params) => instance.get('/chat/conversations', { params }),
    createConversation: (data) => instance.post('/chat/conversations', data),
    getConversation: (id, params) => instance.get(`/chat/conversations/${id}`, { params }),
    sendMessage: (data) => instance.post('/chat/messages', data),
    deleteConversation: (id) => instance.delete(`/chat/conversations/${id}`)
  }
}
'''

with open('src/api/index.js', 'w', encoding='utf-8') as f:
    f.write(api_content)

print('API config updated to port 8001!')