import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { ElMessage } from 'element-plus'
import * as authApi from '@/api/auth'
import { clearToken, getToken, onUnauthorized, setToken } from '@/api/http'
import type { LoginResponse, User } from '@/types'

export type LoginTab = 'password' | 'sms'

export const useUserStore = defineStore('user', () => {
  const token = ref<string | null>(getToken())
  const user = ref<User | null>(null)
  const loginDialogVisible = ref(false)
  const registerDialogVisible = ref(false)
  const loginTab = ref<LoginTab>('password')

  const isLoggedIn = computed(() => Boolean(token.value))
  const displayName = computed(
    () => user.value?.username || user.value?.phone || '未登录用户',
  )
  const avatarText = computed(() => {
    const name = user.value?.username || user.value?.phone
    return name ? name.slice(0, 1).toUpperCase() : '知'
  })

  function applyLogin(result: LoginResponse): void {
    setToken(result.access_token)
    token.value = result.access_token
    user.value = result.user
  }

  function reset(): void {
    clearToken()
    token.value = null
    user.value = null
  }

  async function fetchMe(): Promise<void> {
    if (!token.value) return
    try {
      user.value = await authApi.fetchMe()
    } catch {
      reset()
    }
  }

  async function login(account: string, password: string): Promise<void> {
    const result = await authApi.passwordLogin(account, password)
    applyLogin(result)
  }

  async function smsLogin(phone: string, code: string): Promise<void> {
    const result = await authApi.smsLogin(phone, code)
    applyLogin(result)
  }

  async function register(payload: {
    username: string
    password: string
    phone?: string | null
  }): Promise<void> {
    const result = await authApi.register(payload)
    applyLogin(result)
  }

  async function updateProfile(username: string): Promise<void> {
    user.value = await authApi.updateProfile(username)
  }

  async function changePassword(
    oldPassword: string | null,
    newPassword: string,
  ): Promise<void> {
    await authApi.changePassword(oldPassword, newPassword)
    if (user.value) {
      user.value.has_password = true
    }
  }

  function logout(): void {
    reset()
    ElMessage.success('已退出登录')
  }

  function openLogin(tab: LoginTab = 'password'): void {
    loginTab.value = tab
    registerDialogVisible.value = false
    loginDialogVisible.value = true
  }

  function openRegister(): void {
    loginDialogVisible.value = false
    registerDialogVisible.value = true
  }

  function closeAuth(): void {
    loginDialogVisible.value = false
    registerDialogVisible.value = false
  }

  onUnauthorized(() => {
    const wasLoggedIn = Boolean(token.value)
    reset()
    if (wasLoggedIn) {
      ElMessage.warning('登录已失效，请重新登录')
    }
  })

  return {
    token,
    user,
    loginDialogVisible,
    registerDialogVisible,
    loginTab,
    isLoggedIn,
    displayName,
    avatarText,
    fetchMe,
    login,
    smsLogin,
    register,
    updateProfile,
    changePassword,
    logout,
    openLogin,
    openRegister,
    closeAuth,
  }
})
