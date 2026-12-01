import axios from 'axios'
import { ElMessage } from 'element-plus'

const TOKEN_KEY = 'zhiyuan_token'

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token)
}

export function clearToken(): void {
  localStorage.removeItem(TOKEN_KEY)
}

const http = axios.create({
  baseURL: '/api/v1',
  timeout: 60000,
})

http.interceptors.request.use((config) => {
  const token = getToken()
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

let unauthorizedHandler: (() => void) | null = null

/** 注册登录失效时的处理逻辑（由用户 store 注入） */
export function onUnauthorized(handler: () => void): void {
  unauthorizedHandler = handler
}

http.interceptors.response.use(
  (response) => response,
  (error) => {
    const status: number | undefined = error.response?.status
    const detail: unknown = error.response?.data?.detail

    if (status === 401) {
      clearToken()
      unauthorizedHandler?.()
      return Promise.reject(error)
    }

    const message =
      typeof detail === 'string'
        ? detail
        : status
          ? `请求失败（${status}）`
          : '网络异常，请检查后端服务是否已启动'
    ElMessage.error(message)
    return Promise.reject(error)
  },
)

export default http
