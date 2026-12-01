<script setup lang="ts">
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Iphone, Lock, User } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()

const form = reactive({ username: '', password: '', phone: '' })
const submitting = ref(false)

function isPhone(value: string): boolean {
  return /^1[3-9]\d{9}$/.test(value)
}

async function handleRegister(): Promise<void> {
  if (!form.username.trim() || !form.password) {
    ElMessage.warning('请输入用户名和密码')
    return
  }
  if (form.password.length < 6) {
    ElMessage.warning('密码长度至少 6 位')
    return
  }
  if (form.phone && !isPhone(form.phone)) {
    ElMessage.warning('请输入正确的手机号')
    return
  }
  submitting.value = true
  try {
    await userStore.register({
      username: form.username.trim(),
      password: form.password,
      phone: form.phone || null,
    })
    ElMessage.success('注册成功')
    userStore.closeAuth()
  } catch {
    // 错误提示已由拦截器处理
  } finally {
    submitting.value = false
  }
}

function goLogin(): void {
  userStore.openLogin('password')
}

function goSmsLogin(): void {
  userStore.openLogin('sms')
}
</script>

<template>
  <el-dialog
    v-model="userStore.registerDialogVisible"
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
          <p class="text-base font-semibold text-slate-800">注册知源</p>
          <p class="text-xs text-slate-400">创建账号，开始沉淀你的知识库</p>
        </div>
      </div>
    </template>

    <div class="space-y-4 pt-1">
      <el-input
        v-model="form.username"
        size="large"
        maxlength="64"
        placeholder="用户名"
        :prefix-icon="User"
      />
      <el-input
        v-model="form.password"
        size="large"
        type="password"
        show-password
        placeholder="密码（至少 6 位）"
        :prefix-icon="Lock"
      />
      <el-input
        v-model="form.phone"
        size="large"
        maxlength="11"
        placeholder="手机号（选填）"
        :prefix-icon="Iphone"
        @keyup.enter="handleRegister"
      />
      <el-button
        type="primary"
        size="large"
        class="w-full"
        :loading="submitting"
        @click="handleRegister"
      >
        注册
      </el-button>

      <div class="rounded-xl bg-slate-50 px-4 py-3 text-xs leading-5 text-slate-500">
        也可以使用手机号验证码登录，未注册的手机号验证后将自动创建账号。
        <button class="text-indigo-600 hover:underline" @click="goSmsLogin">
          使用验证码登录
        </button>
      </div>
    </div>

    <div class="mt-2 border-t border-slate-100 pt-3 text-center text-xs text-slate-400">
      已有账号？
      <button class="text-indigo-600 hover:underline" @click="goLogin">去登录</button>
    </div>
  </el-dialog>
</template>
