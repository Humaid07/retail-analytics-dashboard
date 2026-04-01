import axios from 'axios'

const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:7071/api'

const client = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
  timeout: 30000,
})

client.interceptors.response.use(
  (res) => res.data,
  (err) => {
    const message = err.response?.data?.error || err.message || 'Request failed'
    return Promise.reject(new Error(message))
  }
)

export const fetchKPIs = (filters) => client.post('/kpis', filters)
export const fetchTrends = (filters) => client.post('/trends', filters)
export const fetchOutlets = (filters) => client.post('/outlets', filters)
export const fetchSummary = (filters) => client.post('/summary', filters)
export const fetchOpportunities = (filters) => client.post('/opportunities', filters)
export const sendChatMessage = (payload) => client.post('/chat', payload)
