<script setup lang="ts">
import { reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { Setting, SwitchButton } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const settingsVisible = ref(false)

const nameForm = reactive({ username: '' })
const passwordForm = reactive({ oldPassword: '', newPassword: '', confirmPassword: '' })
const savingName = ref(false)
const savingPassword = ref(false)

watch(settingsVisible, (visible) => {
  if (!visible) return
  nameForm.username = userStore.user?.username ?? ''
  passwordForm.oldPassword = ''
  passwordForm.newPassword = ''
  passwordForm.confirmPassword = ''
})

function handleCommand(command: string): void {
  if (command === 'settings') {
    settingsVisible.value = true
  } else if (command === 'logout') {
    userStore.logout()
    settingsVisible.value = false
  }
}

async function handleSaveName(): Promise<void> {
  const username = nameForm.username.trim()
  if (!username) {
    ElMessage.warning('用户名不能为空')
    return
  }
  savingName.value = true
  try {
    await userStore.updateProfile(username)
    ElMessage.success('用户名已更新')
  } catch {
    // 错误提示已由拦截器处理
  } finally {
    savingName.value = false
  }
}

async function handleChangePassword(): Promise<void> {
  if (userStore.user?.has_password && !passwordForm.oldPassword) {
    ElMessage.warning('请输入原密码')
    return
  }
  if (passwordForm.newPassword.length < 6) {
    ElMessage.warning('新密码长度至少 6 位')
    return
  }
  if (passwordForm.newPassword !== passwordForm.confirmPassword) {
    ElMessage.warning('两次输入的新密码不一致')
    return
  }
  savingPassword.value = true
  try {
    await userStore.changePassword(
      userStore.user?.has_password ? passwordForm.oldPassword : null,
      passwordForm.newPassword,
    )
    passwordForm.oldPassword = ''
    passwordForm.newPassword = ''
    passwordForm.confirmPassword = ''
    ElMessage.success('密码修改成功')
  } catch {
    // 错误提示已由拦截器处理
  } finally {
    savingPassword.value = false
  }
}
</script>

<template>
  <div class="border-t border-slate-100 p-3">
    <template v-if="userStore.isLoggedIn">
      <el-dropdown trigger="click" placement="top-start" @command="handleCommand">
        <button
          class="flex w-full items-center gap-3 rounded-xl px-2 py-2 text-left transition hover:bg-slate-100"
        >
          <el-avatar :size="36" class="!bg-indigo-600 text-sm font-medium">
            {{ userStore.avatarText }}
          </el-avatar>
          <div class="min-w-0 flex-1">
            <p class="truncate text-sm font-medium text-slate-700">
              {{ userStore.displayName }}
            </p>
            <p class="truncate text-xs text-slate-400">
              {{ userStore.user?.phone || '个人设置' }}
            </p>
          </div>
          <el-icon class="text-slate-300"><Setting /></el-icon>
        </button>
        <template #dropdown>
          <el-dropdown-menu>
            <el-dropdown-item command="settings" :icon="Setting">个人设置</el-dropdown-item>
            <el-dropdown-item command="logout" :icon="SwitchButton" divided>
              退出登录
            </el-dropdown-item>
          </el-dropdown-menu>
        </template>
      </el-dropdown>
    </template>

    <template v-else>
      <div class="rounded-xl bg-slate-50 p-3">
        <p class="text-xs leading-5 text-slate-500">登录后可保存对话记录、管理知识库</p>
        <div class="mt-2 flex gap-2">
          <el-button type="primary" size="small" class="flex-1" @click="userStore.openLogin()">
            登录
          </el-button>
          <el-button size="small" class="flex-1" @click="userStore.openRegister()">
            注册
          </el-button>
        </div>
      </div>
    </template>

    <el-dialog v-model="settingsVisible" title="个人设置" width="440px" align-center>
      <div class="flex items-center gap-4 pb-4">
        <el-avatar :size="52" class="!bg-indigo-600 text-lg font-medium">
          {{ userStore.avatarText }}
        </el-avatar>
        <div class="min-w-0">
          <p class="truncate text-base font-medium text-slate-800">{{ userStore.displayName }}</p>
          <p class="text-xs text-slate-400">
            用户 ID：{{ userStore.user?.id }} · {{ userStore.user?.phone || '未绑定手机号' }}
          </p>
        </div>
      </div>

      <div class="space-y-3">
        <section class="rounded-xl border border-slate-200 p-4">
          <p class="text-sm font-medium text-slate-700">用户名</p>
          <div class="mt-2 flex gap-2">
            <el-input v-model="nameForm.username" maxlength="64" placeholder="请输入用户名" />
            <el-button type="primary" :loading="savingName" @click="handleSaveName">
              保存
            </el-button>
          </div>
        </section>

        <section class="rounded-xl border border-slate-200 p-4">
          <p class="text-sm font-medium text-slate-700">修改密码</p>
          <p v-if="!userStore.user?.has_password" class="mt-1 text-xs text-slate-400">
            当前账号还未设置密码，可直接设置新密码
          </p>
          <div class="mt-2 space-y-2">
            <el-input
              v-if="userStore.user?.has_password"
              v-model="passwordForm.oldPassword"
              type="password"
              show-password
              placeholder="原密码"
            />
            <el-input
              v-model="passwordForm.newPassword"
              type="password"
              show-password
              placeholder="新密码（至少 6 位）"
            />
            <el-input
              v-model="passwordForm.confirmPassword"
              type="password"
              show-password
              placeholder="确认新密码"
              @keyup.enter="handleChangePassword"
            />
            <el-button
              type="primary"
              class="w-full"
              :loading="savingPassword"
              @click="handleChangePassword"
            >
              修改密码
            </el-button>
          </div>
        </section>
      </div>
    </el-dialog>
  </div>
</template>
