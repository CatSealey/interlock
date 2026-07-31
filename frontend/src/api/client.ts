import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
  'Content-Type': 'application/json',
  },
})

// Optional: Add interceptors for global error handling or logging
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
  // Handle global errors here (e.g., redirect to login on 401)
  console.error('API Error:', error.response?.data || error.message)
  return Promise.reject(error)
  }
)
