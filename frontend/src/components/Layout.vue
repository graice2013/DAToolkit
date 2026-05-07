<template>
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
