<template>
  <div class="register-container">
    <div class="register-box">
      <div class="register-header">
        <div class="logo">
          <div class="logo-icon">📊</div>
          <span class="logo-text">DataMind</span>
        </div>
        <h2>创建账户</h2>
        <p>开始您的数据分析之旅</p>
      </div>
      <el-form :model="registerForm" class="register-form">
        <el-form-item><el-input v-model="registerForm.username" placeholder="请输入用户名"></el-input></el-form-item>
        <el-form-item><el-input v-model="registerForm.email" placeholder="请输入邮箱"></el-input></el-form-item>
        <el-form-item><el-input type="password" v-model="registerForm.password" placeholder="请输入密码"></el-input></el-form-item>
        <el-form-item><el-input type="password" v-model="registerForm.confirmPassword" placeholder="请再次输入密码"></el-input></el-form-item>
        <el-form-item><el-input v-model="registerForm.fullName" placeholder="请输入全名（可选）"></el-input></el-form-item>
        <el-form-item><el-button type="primary" class="register-btn" @click="handleRegister" :loading="loading">{{ loading ? '注册中...' : '注册' }}</el-button></el-form-item>
      </el-form>
      <div class="register-footer"><span>已有账户？</span><a href="/login">立即登录</a></div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { ElMessage } from 'element-plus'

const authStore = useAuthStore()
const registerForm = ref({ username: '', email: '', password: '', confirmPassword: '', fullName: '' })
const loading = ref(false)

const handleRegister = async () => {
  if (!registerForm.value.username || !registerForm.value.email || !registerForm.value.password) {
    ElMessage.warning('请填写必填字段')
    return
  }
  if (registerForm.value.password !== registerForm.value.confirmPassword) {
    ElMessage.warning('两次输入的密码不一致')
    return
  }
  loading.value = true
  try {
    const response = await authStore.register({
      username: registerForm.value.username,
      email: registerForm.value.email,
      password: registerForm.value.password,
      full_name: registerForm.value.fullName || undefined
    })
    if (response.success) {
      ElMessage.success('注册成功，请登录')
      setTimeout(() => { window.location.href = '/login' }, 1000)
    } else {
      ElMessage.error(response.message || '注册失败')
    }
  } catch (error) {
    ElMessage.error('注册失败，请稍后重试')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-container { min-height: 100vh; display: flex; align-items: center; justify-content: center; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
.register-box { background: white; border-radius: 16px; padding: 40px; width: 450px; box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15); }
.register-header { text-align: center; margin-bottom: 32px; }
.logo { display: flex; align-items: center; justify-content: center; gap: 12px; margin-bottom: 16px; }
.logo-icon { width: 48px; height: 48px; background: linear-gradient(135deg, #4f46e5, #818cf8); border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 24px; }
.logo-text { font-size: 24px; font-weight: 700; }
.register-header h2 { font-size: 24px; font-weight: 600; margin: 0 0 8px 0; }
.register-header p { color: #6b7280; margin: 0; }
.register-btn { width: 100%; height: 44px; font-size: 16px; }
.register-footer { text-align: center; color: #6b7280; }
.register-footer a { color: #4f46e5; margin-left: 8px; text-decoration: none; }
</style>
