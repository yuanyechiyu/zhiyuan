<script setup lang="ts">
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ChatDotRound, Collection, Delete, Loading, Plus } from '@element-plus/icons-vue'
import UserPanel from './UserPanel.vue'
import { useConversationStore } from '@/stores/conversation'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const conversationStore = useConversationStore()
const userStore = useUserStore()

const isKnowledgeActive = computed(() => route.path.startsWith('/knowledge'))
const history = computed(() => conversationStore.conversations)

function createNew(): void {
  conversationStore.startNew()
  if (route.path !== '/') {
    router.push('/')
  }
}

function openConversation(id: string): void {
  if (route.path !== `/chat/${id}`) {
    router.push(`/chat/${id}`)
  }
}

function goKnowledge(): void {
  router.push('/knowledge')
}

function formatTime(value: string): string {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return ''
  const now = new Date()
  const sameDay =
    date.getFullYear() === now.getFullYear() &&
    date.getMonth() === now.getMonth() &&
    date.getDate() === now.getDate()
  if (sameDay) {
    return `${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
  }
  if (date.getFullYear() === now.getFullYear()) {
    return `${date.getMonth() + 1}月${date.getDate()}日`
  }
  return `${date.getFullYear()}/${date.getMonth() + 1}/${date.getDate()}`
}

async function removeConversation(id: string): Promise<void> {
  try {
    await ElMessageBox.confirm('确定删除该对话记录吗？', '删除对话', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning',
    })
  } catch {
    return
  }

  try {
    const wasCurrent = conversationStore.currentId === id
    await conversationStore.removeConversation(id)
    ElMessage.success('已删除')
    if (wasCurrent) {
      router.push('/')
    }
  } catch {
    // 错误提示已由拦截器处理
  }
}
</script>

<template>
  <aside class="flex h-full w-[280px] shrink-0 flex-col border-r border-slate-200 bg-white">
    <div class="flex items-center gap-3 px-4 pt-5 pb-4">
      <div
        class="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 text-lg font-semibold text-white shadow-sm"
      >
        知
      </div>
      <div>
        <p class="text-base font-semibold tracking-wide text-slate-800">知源</p>
        <p class="text-xs text-slate-400">知识库智能问答</p>
      </div>
    </div>

    <nav class="mt-4 space-y-1 px-3">
      <button
        class="flex w-full items-center gap-2.5 rounded-lg border border-indigo-100 bg-indigo-50 px-3 py-2.5 text-sm font-medium text-indigo-600 transition hover:border-indigo-200 hover:bg-indigo-100"
        @click="createNew"
      >
        <el-icon :size="17"><Plus /></el-icon>
        新建会话
      </button>
      <button
        class="flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-sm transition"
        :class="
          isKnowledgeActive
            ? 'bg-indigo-50 font-medium text-indigo-600'
            : 'text-slate-600 hover:bg-slate-100'
        "
        @click="goKnowledge"
      >
        <el-icon :size="17"><Collection /></el-icon>
        知识库
      </button>
    </nav>

    <div class="mt-5 flex min-h-0 flex-1 flex-col">
      <div class="flex items-center justify-between px-4 pb-1.5">
        <span class="text-xs font-medium tracking-wide text-slate-400">对话历史</span>
        <span v-if="history.length" class="text-xs text-slate-300">{{ history.length }}</span>
      </div>

      <div class="min-h-0 flex-1 overflow-y-auto px-2 pb-2">
        <div v-if="!userStore.isLoggedIn" class="px-2 py-6 text-center text-xs text-slate-400">
          登录后查看历史对话
        </div>
        <div
          v-else-if="conversationStore.loadingList && !history.length"
          class="flex items-center justify-center gap-2 py-6 text-xs text-slate-400"
        >
          <el-icon class="animate-spin"><Loading /></el-icon>
          加载中
        </div>
        <div v-else-if="!history.length" class="px-2 py-6 text-center text-xs text-slate-400">
          暂无对话记录
        </div>
        <div v-else class="space-y-0.5">
          <div
            v-for="item in history"
            :key="item.id"
            class="group flex cursor-pointer items-center gap-2 rounded-lg px-2.5 py-2 text-sm transition"
            :class="
              conversationStore.currentId === item.id
                ? 'bg-slate-100 text-slate-800'
                : 'text-slate-600 hover:bg-slate-50'
            "
            @click="openConversation(item.id)"
          >
            <el-icon :size="15" class="shrink-0 text-slate-300">
              <ChatDotRound />
            </el-icon>
            <div class="min-w-0 flex-1">
              <p class="truncate leading-5">{{ item.title || '新对话' }}</p>
              <p class="text-[11px] text-slate-300">{{ formatTime(item.updated_at) }}</p>
            </div>
            <button
              class="invisible shrink-0 rounded p-1 text-slate-400 transition hover:bg-white hover:text-rose-500 group-hover:visible"
              title="删除对话"
              @click.stop="removeConversation(item.id)"
            >
              <el-icon :size="14"><Delete /></el-icon>
            </button>
          </div>
        </div>
      </div>
    </div>

    <UserPanel />
  </aside>
</template>
