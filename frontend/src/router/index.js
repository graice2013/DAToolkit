import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  {
    path: '/',
    name: 'Layout',
    component: () => import('@/components/Layout.vue'),
    children: [
      { path: '', name: 'Welcome', component: () => import('@/views/Welcome.vue') },
      { path: 'import', name: 'DataImport', component: () => import('@/views/DataImport.vue') },
      { path: 'analysis', name: 'Analysis', component: () => import('@/views/Analysis.vue') },
      { path: 'visualization', name: 'Visualization', component: () => import('@/views/Visualization.vue') },
      { path: 'report', name: 'Report', component: () => import('@/views/Report.vue') },
      { path: 'assistant', name: 'Assistant', component: () => import('@/views/Assistant.vue') },
      { path: 'projects', name: 'Projects', component: () => import('@/views/Projects.vue') },
    ]
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue')
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  
  if (to.name !== 'Login' && to.name !== 'Register' && !authStore.isAuthenticated) {
    next({ name: 'Login' })
  } else {
    next()
  }
})

export default router
