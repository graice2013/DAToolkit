import os

os.chdir('e:/dev/trae_projects/DAToolkit/frontend')

# Create Layout.vue
layout_content = '''<template>
  <div class="app-container">
    <aside class="sidebar">
      <div class="sidebar-header">
        <div class="logo">
          <div class="logo-icon">📊</div>
          <span class="logo-text">DataMind</span>
        </div>
      </div>

      <nav class="nav-section">
        <div class="nav-section-title">开始</div>
        <div class="nav-item" @click="$router.push('/')">🏠 首页</div>
        <div class="nav-item" @click="$router.push('/import')">📥 数据导入</div>
      </nav>

      <nav class="nav-section">
        <div class="nav-section-title">数据分析</div>
        <div class="nav-item" @click="$router.push('/analysis')">📈 数据分析</div>
        <div class="nav-item" @click="$router.push('/visualization')">📊 数据可视化</div>
        <div class="nav-item" @click="$router.push('/report')">📄 报告生成</div>
      </nav>

      <nav class="nav-section">
        <div class="nav-section-title">智能助手</div>
        <div class="nav-item" @click="$router.push('/assistant')">🤖 AI助手</div>
      </nav>

      <nav class="nav-section">
        <div class="nav-section-title">项目</div>
        <div class="nav-item" @click="$router.push('/projects')">📁 项目管理</div>
      </nav>

      <div class="sidebar-footer">
        <div class="user-info">
          <div class="user-avatar">{{ authStore.user?.full_name?.[0] || '用' }}</div>
          <div class="user-name">{{ authStore.user?.full_name || authStore.user?.username }}</div>
        </div>
        <button class="logout-btn" @click="handleLogout">退出登录</button>
      </div>
    </aside>

    <main class="main-content">
      <header class="main-header">
        <h1 class="page-title">{{ pageTitle }}</h1>
        <div class="header-actions">
          <button class="btn btn-primary" @click="showCreateProject">+ 新建项目</button>
        </div>
      </header>
      <div class="content-area">
        <router-view />
      </div>
    </main>

    <el-dialog title="创建项目" v-model="showProjectModal">
      <el-form :model="projectForm">
        <el-form-item label="项目名称">
          <el-input v-model="projectForm.name" placeholder="请输入项目名称"></el-input>
        </el-form-item>
        <el-form-item label="项目描述">
          <el-input v-model="projectForm.description" placeholder="请输入项目描述"></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showProjectModal = false">取消</el-button>
        <el-button type="primary" @click="createProject">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useProjectsStore } from '@/stores/projects'
import { ElMessage } from 'element-plus'

const authStore = useAuthStore()
const projectsStore = useProjectsStore()

const showProjectModal = ref(false)
const projectForm = ref({ name: '', description: '' })

const pageTitle = computed(() => {
  const titles = {
    'Welcome': '首页',
    'DataImport': '数据导入',
    'Analysis': '数据分析',
    'Visualization': '数据可视化',
    'Report': '报告生成',
    'Assistant': 'AI智能助手',
    'Projects': '项目管理'
  }
  return titles[route.name] || 'DataMind'
})

const route = { name: 'Welcome' }

const showCreateProject = () => {
  showProjectModal.value = true
}

const createProject = async () => {
  if (!projectForm.value.name) {
    ElMessage.warning('请输入项目名称')
    return
  }
  await projectsStore.createProject(projectForm.value)
  ElMessage.success('项目创建成功')
  showProjectModal.value = false
  projectForm.value = { name: '', description: '' }
}

const handleLogout = () => {
  authStore.logout()
  window.location.href = '/login'
}
</script>

<style scoped>
.app-container { display: flex; min-height: 100vh; }
.sidebar { width: 260px; background: #fff; border-right: 1px solid #e5e7eb; position: fixed; height: 100vh; }
.sidebar-header { padding: 24px; border-bottom: 1px solid #e5e7eb; }
.logo { display: flex; align-items: center; gap: 12px; }
.logo-icon { width: 40px; height: 40px; background: linear-gradient(135deg, #4f46e5, #818cf8); border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 20px; }
.logo-text { font-size: 20px; font-weight: 700; }
.nav-section { padding: 16px 12px; }
.nav-section-title { font-size: 11px; font-weight: 600; color: #6b7280; text-transform: uppercase; padding: 8px 12px; }
.nav-item { padding: 12px; border-radius: 8px; color: #6b7280; cursor: pointer; }
.nav-item:hover { background: #f9fafb; color: #1f2937; }
.sidebar-footer { margin-top: auto; padding: 16px; border-top: 1px solid #e5e7eb; }
.user-info { display: flex; align-items: center; gap: 12px; padding: 12px; }
.user-avatar { width: 40px; height: 40px; border-radius: 50%; background: linear-gradient(135deg, #4f46e5, #818cf8); display: flex; align-items: center; justify-content: center; color: white; font-weight: 600; }
.user-name { font-weight: 500; font-size: 14px; }
.logout-btn { width: 100%; margin-top: 12px; padding: 10px; background: #f9fafb; border: 1px solid #e5e7eb; border-radius: 8px; cursor: pointer; color: #ef4444; }
.main-content { flex: 1; margin-left: 260px; min-height: 100vh; }
.main-header { background: #fff; border-bottom: 1px solid #e5e7eb; padding: 16px 32px; display: flex; align-items: center; justify-content: space-between; position: sticky; top: 0; z-index: 50; }
.page-title { font-size: 20px; font-weight: 600; }
.header-actions { display: flex; gap: 12px; }
.btn { padding: 8px 16px; border-radius: 8px; border: none; cursor: pointer; font-size: 14px; font-weight: 500; }
.btn-primary { background: #4f46e5; color: white; }
.content-area { padding: 32px; }
</style>
'''

with open('src/components/Layout.vue', 'w', encoding='utf-8') as f:
    f.write(layout_content)
print('src/components/Layout.vue created!')

# Create Login.vue
login_content = '''<template>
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
'''

with open('src/views/Login.vue', 'w', encoding='utf-8') as f:
    f.write(login_content)
print('src/views/Login.vue created!')

# Create Register.vue
register_content = '''<template>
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
'''

with open('src/views/Register.vue', 'w', encoding='utf-8') as f:
    f.write(register_content)
print('src/views/Register.vue created!')

# Create Welcome.vue
welcome_content = '''<template>
  <div class="welcome-screen">
    <div class="welcome-icon">🚀</div>
    <h1 class="welcome-title">欢迎使用 DataMind</h1>
    <p class="welcome-desc">智能数据分析平台，通过自然语言或拖拽操作，轻松完成从数据导入到报告生成的全流程分析</p>
    <div class="quick-actions">
      <div class="quick-action-card" @click="$router.push('/import')">
        <div class="quick-action-icon">📊</div>
        <h3>导入数据</h3>
        <p>支持Excel、CSV、JSON、API等多种数据源导入</p>
      </div>
      <div class="quick-action-card" @click="$router.push('/assistant')">
        <div class="quick-action-icon">🤖</div>
        <h3>AI智能分析</h3>
        <p>用自然语言描述需求，AI自动完成分析</p>
      </div>
      <div class="quick-action-card" @click="$router.push('/analysis')">
        <div class="quick-action-icon">📈</div>
        <h3>数据分析</h3>
        <p>拖拽式操作，灵活配置分析维度</p>
      </div>
    </div>
    <div class="stats-section">
      <h3>数据概览</h3>
      <div class="stats-grid">
        <div class="stat-card"><div class="stat-icon blue">📁</div><div class="stat-value">{{ stats.files }}</div><div class="stat-label">数据文件</div></div>
        <div class="stat-card"><div class="stat-icon green">📊</div><div class="stat-value">{{ stats.records.toLocaleString() }}</div><div class="stat-label">数据记录</div></div>
        <div class="stat-card"><div class="stat-icon yellow">🔄</div><div class="stat-value">{{ stats.projects }}</div><div class="stat-label">项目数</div></div>
        <div class="stat-card"><div class="stat-icon purple">✅</div><div class="stat-value">{{ stats.quality }}%</div><div class="stat-label">数据质量</div></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
const stats = ref({ files: 1258, records: 86542, projects: 12, quality: 98 })
</script>

<style scoped>
.welcome-screen { max-width: 1200px; margin: 0 auto; }
.welcome-icon { width: 80px; height: 80px; background: #eef2ff; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 36px; margin: 0 auto 24px; }
.welcome-title { font-size: 28px; font-weight: 700; text-align: center; margin-bottom: 12px; }
.welcome-desc { font-size: 16px; color: #6b7280; text-align: center; margin-bottom: 32px; max-width: 600px; margin-left: auto; margin-right: auto; }
.quick-actions { display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; margin-bottom: 48px; }
.quick-action-card { padding: 24px; border: 2px solid #e5e7eb; border-radius: 12px; cursor: pointer; transition: all 0.3s; text-align: left; }
.quick-action-card:hover { border-color: #4f46e5; box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1); transform: translateY(-2px); }
.quick-action-icon { width: 48px; height: 48px; background: #eef2ff; border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 24px; margin-bottom: 16px; }
.quick-action-title { font-size: 16px; font-weight: 600; margin-bottom: 8px; }
.quick-action-desc { font-size: 14px; color: #6b7280; }
.stats-section h3 { font-size: 18px; font-weight: 600; margin-bottom: 16px; }
.stats-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; }
.stat-card { background: white; border-radius: 12px; padding: 20px; border: 1px solid #e5e7eb; }
.stat-icon { width: 40px; height: 40px; border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 20px; margin-bottom: 12px; }
.stat-icon.blue { background: #dbeafe; } .stat-icon.green { background: #d1fae5; } .stat-icon.yellow { background: #fef3c7; } .stat-icon.purple { background: #ede9fe; }
.stat-value { font-size: 28px; font-weight: 700; margin-bottom: 4px; }
.stat-label { font-size: 14px; color: #6b7280; }
</style>
'''

with open('src/views/Welcome.vue', 'w', encoding='utf-8') as f:
    f.write(welcome_content)
print('src/views/Welcome.vue created!')

# Create simple placeholder views
views = ['DataImport.vue', 'Analysis.vue', 'Visualization.vue', 'Report.vue', 'Assistant.vue', 'Projects.vue']
for view in views:
    content = f'''<template>
  <div class="page-{view.replace('.vue', '')}">
    <h2>{{ view.replace('.vue', '') }}</h2>
    <p>页面开发中...</p>
  </div>
</template>
'''
    with open(f'src/views/{view}', 'w', encoding='utf-8') as f:
        f.write(content)
    print(f'src/views/{view} created!')

print('All view files created!')