import axios from 'axios'
import { APP_CONFIG } from '@/config/env'
import { clearAccessToken, getAccessToken } from '@/utils/authToken'

export const API_BASE_URL = APP_CONFIG.apiBaseUrl

const request = axios.create({
  baseURL: API_BASE_URL,
  timeout: 300000
})

request.interceptors.request.use((config) => {
  const token = getAccessToken()

  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }

  return config
})

request.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      clearAccessToken()
      window.location.href = '/'
    }

    return Promise.reject(error)
  }
)

export default request
