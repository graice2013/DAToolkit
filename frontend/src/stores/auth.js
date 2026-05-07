import { defineStore } from 'pinia'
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
