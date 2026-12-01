<script setup lang="ts">
import { onMounted, watch } from 'vue'
import AppSidebar from '@/components/sidebar/AppSidebar.vue'
import LoginDialog from '@/components/auth/LoginDialog.vue'
import RegisterDialog from '@/components/auth/RegisterDialog.vue'
import { useUserStore } from '@/stores/user'
import { useConversationStore } from '@/stores/conversation'
import { useKnowledgeStore } from '@/stores/knowledge'

const userStore = useUserStore()
const conversationStore = useConversationStore()
const knowledgeStore = useKnowledgeStore()

async function loadUserData(): Promise<void> {
  await Promise.all([conversationStore.loadConversations(), knowledgeStore.load()])
}

onMounted(async () => {
  if (userStore.token) {
    await userStore.fetchMe()
  }
  if (userStore.isLoggedIn) {
    await loadUserData()
  }
})

watch(
  () => userStore.isLoggedIn,
  async (loggedIn) => {
    if (loggedIn) {
      await loadUserData()
    } else {
      conversationStore.reset()
      knowledgeStore.reset()
    }
  },
)
</script>

<template>
  <div class="flex h-full overflow-hidden bg-slate-50 text-slate-800">
    <AppSidebar />
    <main class="flex min-w-0 flex-1 flex-col bg-white">
      <router-view />
    </main>
    <LoginDialog />
    <RegisterDialog />
  </div>
</template>
