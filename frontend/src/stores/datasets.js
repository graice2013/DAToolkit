import { defineStore } from 'pinia'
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
