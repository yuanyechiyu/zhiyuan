<script setup lang="ts">
import { onBeforeUnmount, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Iphone, Lock, User } from '@element-plus/icons-vue'
import { sendSmsCode } from '@/api/auth'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()

const passwordForm = reactive({ account: '', password: '' })
const smsForm = reactive({ phone: '', code: '' })

const submitting = ref(false)
const countdown = ref(0)
let timer: ReturnType<typeof setInterval> | null = null

function isPhone(value: string): boolean {
  return /^1[3-9]\d{9}$/.test(value)
}

function startCountdown(): void {
  countdown.value = 60
  timer = setInterval(() => {
    countdown.value -= 1
    if (countdown.value <= 0 && timer) {
      clearInterval(timer)
      timer = null
    }
  }, 1000)
}

async function handleSendCode(): Promise<void> {
  if (countdown.value > 0) return
  if (!isPhone(smsForm.phone)) {
    ElMessage.warning('请输入正确的手机号')
    return
  }
  try {
    await sendSmsCode(smsForm.phone)
    ElMessage.success('验证码已发送')
    startCountdown()
  } catch {
    // 错误提示已由拦截器处理
  }
}

async function handlePasswordLogin(): Promise<void> {
  if (!passwordForm.account || !passwordForm.password) {
    ElMessage.warning('请输入账号和密码')
    return
  }
  submitting.value = true
  try {
    await userStore.login(passwordForm.account.trim(), passwordForm.password)
    ElMessage.success('登录成功')
    userStore.closeAuth()
  } catch {
    // 错误提示已由拦截器处理
  } finally {
    submitting.value = false
  }
}

async function handleSmsLogin(): Promise<void> {
  if (!isPhone(smsForm.phone) || !smsForm.code) {
    ElMessage.warning('请输入手机号和验证码')
    return
  }
  submitting.value = true
  try {
    await userStore.smsLogin(smsForm.phone, smsForm.code.trim())
    ElMessage.success('登录成功')
    userStore.closeAuth()
  } catch {
    // 错误提示已由拦截器处理
  } finally {
    submitting.value = false
  }
}

function goRegister(): void {
  userStore.openRegister()
}

onBeforeUnmount(() => {
  if (timer) clearInterval(timer)
})
</script>

<template>
  <el-dialog
    v-model="userStore.loginDialogVisible"
    width="440px"
    :show-close="true"
    align-center
    class="auth-dialog"
    :close-on-click-modal="false"
  >
    <template #header>
      <div class="flex items-center gap-3">
        <div
          class="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-600 text-lg font-semibold text-white"
        >
          知
        </div>
        <div>
          <p class="text-base font-semibold text-slate-800">登录知源</p>
          <p class="text-xs text-slate-400">登录后可保存对话记录与知识库</p>
        </div>
      </div>
    </template>

    <el-tabs v-model="userStore.loginTab" class="auth-tabs">
      <el-tab-pane label="密码登录" name="password">
        <div class="space-y-4 pt-2">
          <el-input
            v-model="passwordForm.account"
            size="large"
            placeholder="用户名或手机号"
            :prefix-icon="User"
            @keyup.enter="handlePasswordLogin"
          />
          <el-input
            v-model="passwordForm.password"
            size="large"
            type="password"
            show-password
            placeholder="请输入密码"
            :prefix-icon="Lock"
            @keyup.enter="handlePasswordLogin"
          />
          <el-button
            type="primary"
            size="large"
            class="w-full"
            :loading="submitting"
            @click="handlePasswordLogin"
          >
            登录
          </el-button>
        </div>
      </el-tab-pane>

      <el-tab-pane label="验证码登录" name="sms">
        <div class="space-y-4 pt-2">
          <el-input
            v-model="smsForm.phone"
            size="large"
            maxlength="11"
            placeholder="请输入手机号"
            :prefix-icon="Iphone"
          />
          <div class="flex gap-3">
            <el-input
              v-model="smsForm.code"
              size="large"
              maxlength="6"
              placeholder="验证码"
              @keyup.enter="handleSmsLogin"
            />
            <el-button
              size="large"
              class="w-32 shrink-0"
              :disabled="countdown > 0"
              @click="handleSendCode"
            >
              {{ countdown > 0 ? `${countdown}s 后重发` : '获取验证码' }}
            </el-button>
          </div>
          <el-button
            type="primary"
            size="large"
            class="w-full"
            :loading="submitting"
            @click="handleSmsLogin"
          >
            登录 / 注册
          </el-button>
          <p class="text-center text-xs text-slate-400">未注册的手机号验证后将自动创建账号</p>
        </div>
      </el-tab-pane>
    </el-tabs>

    <div class="mt-2 border-t border-slate-100 pt-3 text-center text-xs text-slate-400">
      还没有账号？
      <button class="text-indigo-600 hover:underline" @click="goRegister">立即注册</button>
    </div>
  </el-dialog>
</template>

<style scoped>
.auth-tabs :deep(.el-tabs__nav-wrap::after) {
  height: 1px;
  background-color: #f1f5f9;
}
</style>
