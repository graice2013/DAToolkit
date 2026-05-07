<template>
  <div class="login-container">
    <div class="login-box">
      <div class="login-header">
        <div class="logo">
          <div class="logo-icon">📊</div>
          <span class="logo-text">DataMind</span>
        </div>
        <h2>欢迎回来</h2>
        <p>请登录您的账户</p>
      </div>
      <el-form :model="loginForm" class="login-form">
        <el-form-item>
          <el-input v-model="loginForm.username" placeholder="请输入用户名"></el-input>
        </el-form-item>
        <el-form-item>
          <el-input type="password" v-model="loginForm.password" placeholder="请输入密码" @keyup.enter="handleLogin"></el-input>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" class="login-btn" @click="handleLogin" :loading="loading">{{ loading ? '登录中...' : '登录' }}</el-button>
        </el-form-item>
      </el-form>
      <div class="login-footer">
        <span>还没有账户？</span>
        <a href="/register">立即注册</a>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'

const authStore = useAuthStore()
const loginForm = ref({ username: '', password: '' })
const loading = ref(false)

const handleLogin = async () => {
  if (!loginForm.value.username || !loginForm.value.password) {
    ElMessage.warning('请输入用户名和密码')
    return
  }
  loading.value = true
  try {
    const response = await authStore.login(loginForm.value.username, loginForm.value.password)
    if (response.success) {
      ElMessage.success('登录成功')
      setTimeout(() => { window.location.href = '/' }, 500)
    } else {
      ElMessage.error(response.message || '登录失败')
    }
  } catch (error) {
    ElMessage.error('登录失败，请稍后重试')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container { min-height: 100vh; display: flex; align-items: center; justify-content: center; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
.login-box { background: white; border-radius: 16px; padding: 40px; width: 400px; box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15); }
.login-header { text-align: center; margin-bottom: 32px; }
.logo { display: flex; align-items: center; justify-content: center; gap: 12px; margin-bottom: 16px; }
.logo-icon { width: 48px; height: 48px; background: linear-gradient(135deg, #4f46e5, #818cf8); border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 24px; }
.logo-text { font-size: 24px; font-weight: 700; }
.login-header h2 { font-size: 24px; font-weight: 600; margin: 0 0 8px 0; }
.login-header p { color: #6b7280; margin: 0; }
.login-btn { width: 100%; height: 44px; font-size: 16px; }
.login-footer { text-align: center; color: #6b7280; }
.login-footer a { color: #4f46e5; margin-left: 8px; text-decoration: none; }
</style>
