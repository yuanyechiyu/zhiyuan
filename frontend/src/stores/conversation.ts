import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { ElMessage } from 'element-plus'
import {
  deleteConversation,
  listConversations,
  listMessages,
  streamChat,
  StreamError,
} from '@/api/chat'
import { getToken } from '@/api/http'
import { useUserStore } from './user'
import type { ChatMessage, ChatMode, ChatScope, Conversation } from '@/types'

interface SendOptions {
  scope: ChatScope
  knowledgeBaseIds: number[]
  mode: ChatMode
}

function isAbortError(error: unknown): boolean {
  return error instanceof DOMException && error.name === 'AbortError'
}

export const useConversationStore = defineStore('conversation', () => {
  const conversations = ref<Conversation[]>([])
  const currentId = ref<string | null>(null)
  const messages = ref<ChatMessage[]>([])
  const loadingList = ref(false)
  const loadingMessages = ref(false)
  const streaming = ref(false)

  let controller: AbortController | null = null

  const currentConversation = computed(
    () => conversations.value.find((item) => item.id === currentId.value) ?? null,
  )
  const currentTitle = computed(() => currentConversation.value?.title || '新对话')

  async function loadConversations(): Promise<void> {
    if (!getToken()) {
      conversations.value = []
      return
    }
    loadingList.value = true
    try {
      conversations.value = await listConversations()
    } catch {
      // 错误提示已由 axios 拦截器统一处理
    } finally {
      loadingList.value = false
    }
  }

  async function openConversation(conversationId: string): Promise<void> {
    stopStreaming()
    currentId.value = conversationId
    loadingMessages.value = true
    try {
      messages.value = await listMessages(conversationId)
    } catch {
      messages.value = []
    } finally {
      loadingMessages.value = false
    }
  }

  function startNew(): void {
    stopStreaming()
    currentId.value = null
    messages.value = []
  }

  function stopStreaming(): void {
    controller?.abort()
    controller = null
  }

  async function send(question: string, options: SendOptions): Promise<boolean> {
    const userStore = useUserStore()
    if (!userStore.isLoggedIn) {
      userStore.openLogin()
      return false
    }

    const text = question.trim()
    if (!text || streaming.value) return false

    messages.value.push({ role: 'user', content: text, sources: null })
    messages.value.push({
      role: 'assistant',
      content: '',
      sources: null,
      mode: options.mode,
      pending: true,
    })
    const target = messages.value[messages.value.length - 1]
    if (!target) return false

    streaming.value = true
    controller = new AbortController()

    try {
      await streamChat(
        {
          conversation_id: currentId.value,
          question: text,
          scope: options.scope,
          knowledge_base_ids: options.knowledgeBaseIds,
          mode: options.mode,
        },
        {
          onMeta: (data) => {
            currentId.value = data.conversation_id
          },
          onDelta: (content) => {
            target.pending = false
            target.content += content
          },
          onSources: (data) => {
            target.sources = data.sources
          },
          onDone: (data) => {
            currentId.value = data.conversation_id
          },
        },
        controller.signal,
      )
    } catch (error) {
      if (isAbortError(error)) {
        if (!target.content) {
          const index = messages.value.indexOf(target)
          if (index !== -1) messages.value.splice(index, 1)
        }
      } else {
        const message = error instanceof Error ? error.message : '回答生成失败'
        target.error = true
        target.content ||= message
        ElMessage.error(message)
        if (error instanceof StreamError && error.status === 401) {
          userStore.openLogin()
        }
      }
    } finally {
      target.pending = false
      streaming.value = false
      controller = null
      await loadConversations()
    }

    return true
  }

  async function removeConversation(conversationId: string): Promise<void> {
    await deleteConversation(conversationId)
    if (currentId.value === conversationId) {
      startNew()
    }
    await loadConversations()
  }

  function reset(): void {
    stopStreaming()
    conversations.value = []
    messages.value = []
    currentId.value = null
    loadingMessages.value = false
    streaming.value = false
  }

  return {
    conversations,
    currentId,
    messages,
    loadingList,
    loadingMessages,
    streaming,
    currentConversation,
    currentTitle,
    loadConversations,
    openConversation,
    startNew,
    stopStreaming,
    send,
    removeConversation,
    reset,
  }
})
