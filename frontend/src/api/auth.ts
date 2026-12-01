import http from './http'
import type { LoginResponse, User } from '@/types'

export async function sendSmsCode(phone: string): Promise<void> {
  await http.post('/auth/sms/send', { phone })
}

export async function smsLogin(phone: string, code: string): Promise<LoginResponse> {
  const { data } = await http.post<LoginResponse>('/auth/sms/login', { phone, code })
  return data
}

export async function passwordLogin(account: string, password: string): Promise<LoginResponse> {
  const { data } = await http.post<LoginResponse>('/auth/login', { account, password })
  return data
}

export async function register(payload: {
  username: string
  password: string
  phone?: string | null
}): Promise<LoginResponse> {
  const { data } = await http.post<LoginResponse>('/auth/register', payload)
  return data
}

export async function fetchMe(): Promise<User> {
  const { data } = await http.get<User>('/auth/me')
  return data
}

export async function setPassword(password: string, code: string): Promise<void> {
  await http.post('/auth/set-password', { password, code })
}

export async function updateProfile(username: string): Promise<User> {
  const { data } = await http.patch<User>('/auth/profile', { username })
  return data
}

export async function changePassword(
  oldPassword: string | null,
  newPassword: string,
): Promise<void> {
  await http.post('/auth/change-password', {
    old_password: oldPassword,
    new_password: newPassword,
  })
}
