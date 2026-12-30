import axios from 'axios'

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api'

export const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('wattwise_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('wattwise_token')
      localStorage.removeItem('wattwise_user')
    }
    return Promise.reject(error)
  }
)

export async function loginUser(email, password) {
  const { data } = await api.post('/auth/login', { email, password })
  return data
}

export async function registerUser({ name, email, password, household_name }) {
  const { data } = await api.post('/auth/register', {
    name,
    email,
    password,
    household_name,
  })
  return data
}

export async function fetchSummary() {
  const { data } = await api.get('/reports/summary')
  return data
}

export async function fetchDailyUsage(days = 30) {
  const { data } = await api.get('/reports/daily', { params: { days } })
  return data
}

export async function uploadCsvFile(file) {
  const formData = new FormData()
  formData.append('file', file)
  const { data } = await api.post('/data/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  return data
}

export async function sendAiChat(payload) {
  const { data } = await api.post('/ai/chat', payload)
  return data
}

export async function fetchAiRecommendations(payload) {
  const { data } = await api.post('/ai/recommendations', payload)
  return data
}

export async function fetchAiMonthlyReport(payload) {
  const { data } = await api.post('/ai/monthly-report', payload)
  return data
}

export async function runMlPrediction(task, parameters = {}, householdId = null) {
  const payload = { task, parameters }
  if (householdId) payload.household_id = householdId
  const { data } = await api.post('/ml/predict', payload)
  return data
}
