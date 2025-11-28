import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
})

export const searchSuppliers = async (query, topK = 5) => {
  try {
    const response = await apiClient.post('/api/search', {
      query,
      top_k: topK
    })
    // Convert BINs to strings to remove decimal points
    const data = response.data
    if (data.bins) {
      data.bins = data.bins.map(bin => String(bin).split('.')[0])
    }
    return data
  } catch (error) {
    console.error('Search error:', error)
    throw error
  }
}

export const getSupplierAssessment = async (bin) => {
  try {
    const response = await apiClient.get(`/api/supplier/${bin}`)
    return response.data
  } catch (error) {
    console.error('Assessment error:', error)
    throw error
  }
}

export const healthCheck = async () => {
  try {
    const response = await apiClient.get('/api/health')
    return response.data
  } catch (error) {
    console.error('Health check error:', error)
    throw error
  }
}

export default {
  searchSuppliers,
  getSupplierAssessment,
  healthCheck
}
