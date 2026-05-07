import { defineStore } from 'pinia'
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
