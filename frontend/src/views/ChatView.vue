<script setup lang="ts">
import { computed, nextTick, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Promotion, VideoPause } from '@element-plus/icons-vue'
import { useConversationStore } from '@/stores/conversation'
import { useKnowledgeStore } from '@/stores/knowledge'
import { useUserStore } from '@/stores/user'
import type { ChatMode, ChatScope } from '@/types'
import { renderMarkdown } from '@/utils/markdown'
import 'highlight.js/styles/github.css'

const route = useRoute()
const router = useRouter()
const conversationStore = useConversationStore()
const knowledgeStore = useKnowledgeStore()
const userStore = useUserStore()

const input = ref('')
const scope = ref<ChatScope>('all')
const selectedKbIds = ref<number[]>([])
const mode = ref<ChatMode>('balanced')
const listRef = ref<HTMLElement | null>(null)

const prompts = [
  '帮我总结知识库的核心内容',
  '有哪些文档提到了关键指标？',
  '根据资料整理一份要点清单',
]

const scopeOptions: { label: string; value: ChatScope }[] = [
  { label: '全部知识库', value: 'all' },
  { label: '指定知识库', value: 'multiple' },
  { label: '不检索', value: 'none' },
]

const modeOptions: { label: string; value: ChatMode }[] = [
  { label: '快速', value: 'fast' },
  { label: '均衡', value: 'balanced' },
  { label: '深度', value: 'extreme' },
]

const messages = computed(() => conversationStore.messages)
const streaming = computed(() => conversationStore.streaming)

watch(
  () => route.params.id,
  async (value) => {
    const id = typeof value === 'string' ? value : null
    if (id) {
      if (conversationStore.currentId !== id) {
        await conversationStore.openConversation(id)
        scrollToBottom()
      }
    } else {
      conversationStore.startNew()
    }
  },
  { immediate: true },
)

watch(
  () => conversationStore.currentId,
  (id) => {
    if (id && route.path !== `/chat/${id}`) {
      router.replace(`/chat/${id}`)
    }
  },
)

const contentLength = computed(() =>
  messages.value.reduce((total, message) => total + message.content.length, 0),
)

watch(contentLength, () => {
  scrollToBottom()
})

watch(
  () => conversationStore.currentId,
  () => {
    scrollToBottom()
  },
)

function scrollToBottom(): void {
  nextTick(() => {
    const el = listRef.value
    if (el) {
      el.scrollTop = el.scrollHeight
    }
  })
}

function handleKeydown(event: Event | KeyboardEvent): void {
  if (!(event instanceof KeyboardEvent)) return
  if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) {
    event.preventDefault()
    handleSend()
  }
}

async function handleSend(): Promise<void> {
  const text = input.value.trim()
  if (!text || streaming.value) return

  if (!userStore.isLoggedIn) {
    userStore.openLogin()
    return
  }
  if (scope.value === 'multiple' && selectedKbIds.value.length === 0) {
    ElMessage.warning('请先选择要检索的知识库')
    return
  }

  let effectiveScope: ChatScope = scope.value
  if (scope.value === 'multiple' && selectedKbIds.value.length === 1) {
    effectiveScope = 'single'
  }

  input.value = ''
  await conversationStore.send(text, {
    scope: effectiveScope,
    knowledgeBaseIds: selectedKbIds.value,
    mode: mode.value,
  })
}

function usePrompt(prompt: string): void {
  input.value = prompt
}
</script>

<template>
  <div class="flex h-full min-h-0 flex-col">
    <header class="flex h-16 shrink-0 items-center justify-between border-b border-slate-100 px-6">
      <div class="flex min-w-0 items-center gap-2">
        <span class="truncate text-sm font-medium text-slate-700">
          {{ conversationStore.currentTitle }}
        </span>
        <el-tag v-if="streaming" size="small" type="warning" effect="plain">生成中</el-tag>
      </div>
      <span class="hidden text-xs text-slate-400 sm:block">
        {{ knowledgeStore.total }} 个知识库可用
      </span>
    </header>

    <div ref="listRef" class="min-h-0 flex-1 overflow-y-auto">
      <div
        v-if="conversationStore.loadingMessages"
        class="flex h-full items-center justify-center gap-2 text-sm text-slate-400"
      >
        <span class="inline-block h-4 w-4 animate-spin rounded-full border-2 border-slate-200 border-t-indigo-500" />
        正在加载对话
      </div>

      <div v-else-if="!messages.length" class="flex h-full flex-col items-center justify-center px-6">
        <div
          class="flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-indigo-500 to-violet-600 text-2xl font-semibold text-white shadow-md shadow-indigo-200"
        >
          知
        </div>
        <h1 class="mt-6 text-2xl font-semibold text-slate-800">
          你好，{{ userStore.isLoggedIn ? userStore.displayName : '欢迎使用知源' }}
        </h1>
        <p class="mt-2 text-sm text-slate-400">基于你的知识库，给出有据可依的回答</p>

        <div class="mt-8 grid w-full max-w-2xl grid-cols-1 gap-3 sm:grid-cols-3">
          <button
            v-for="prompt in prompts"
            :key="prompt"
            class="rounded-xl border border-slate-200 bg-white px-4 py-3 text-left text-sm text-slate-600 transition hover:border-indigo-200 hover:bg-indigo-50/50 hover:text-indigo-600"
            @click="usePrompt(prompt)"
          >
            {{ prompt }}
          </button>
        </div>

        <p v-if="!userStore.isLoggedIn" class="mt-6 text-xs text-slate-400">
          登录后即可开始对话
          <button class="text-indigo-600 hover:underline" @click="userStore.openLogin()">
            去登录
          </button>
        </p>
      </div>

      <div v-else class="mx-auto max-w-3xl space-y-8 px-6 py-8">
        <div
          v-for="(message, index) in messages"
          :key="message.id ?? index"
          class="flex gap-3"
          :class="message.role === 'user' ? 'justify-end' : 'justify-start'"
        >
          <template v-if="message.role === 'assistant'">
            <div
              class="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-gradient-to-br from-indigo-500 to-violet-600 text-sm font-medium text-white"
            >
              知
            </div>
          </template>

          <div :class="message.role === 'user' ? 'max-w-[80%]' : 'min-w-0 max-w-[85%]'">
            <template v-if="message.role === 'user'">
              <div
                class="whitespace-pre-wrap break-words rounded-2xl rounded-br-md bg-indigo-600 px-4 py-2.5 text-sm leading-6 text-white shadow-sm"
              >
                {{ message.content }}
              </div>
            </template>

            <template v-else>
              <div
                class="markdown-body text-[15px] leading-7"
                :class="message.error ? 'text-rose-500' : 'text-slate-700'"
                v-html="renderMarkdown(message.content)"
              />

              <div v-if="message.pending" class="mt-2 flex items-center gap-1.5">
                <span class="h-1.5 w-1.5 animate-bounce rounded-full bg-slate-300 [animation-delay:0ms]" />
                <span class="h-1.5 w-1.5 animate-bounce rounded-full bg-slate-300 [animation-delay:150ms]" />
                <span class="h-1.5 w-1.5 animate-bounce rounded-full bg-slate-300 [animation-delay:300ms]" />
              </div>

              <details
                v-if="message.sources && message.sources.length"
                class="mt-3 rounded-xl border border-slate-200 bg-slate-50/70 px-3 py-2"
              >
                <summary class="cursor-pointer select-none text-xs text-slate-500">
                  引用来源 · {{ message.sources.length }} 条
                </summary>
                <ul class="mt-2 space-y-2">
                  <li
                    v-for="(source, sourceIndex) in message.sources"
                    :key="`${source.document_id}-${source.chunk_index}-${sourceIndex}`"
                    class="rounded-lg border border-slate-100 bg-white px-3 py-2"
                  >
                    <p class="text-xs font-medium text-slate-600">
                      {{ source.document_name }}
                      <span class="font-normal text-slate-400">
                        · {{ source.knowledge_base_name }}
                      </span>
                    </p>
                    <p class="mt-1 line-clamp-3 text-xs leading-5 text-slate-500">
                      {{ source.content }}
                    </p>
                  </li>
                </ul>
              </details>
            </template>
          </div>
        </div>
      </div>
    </div>

    <div class="shrink-0 border-t border-slate-100 bg-white px-6 py-4">
      <div class="mx-auto max-w-3xl">
        <div
          class="rounded-2xl border border-slate-200 bg-white shadow-sm transition focus-within:border-indigo-300 focus-within:ring-2 focus-within:ring-indigo-100"
        >
          <el-input
            v-model="input"
            type="textarea"
            :autosize="{ minRows: 1, maxRows: 5 }"
            resize="none"
            class="composer-input"
            placeholder="输入问题，Enter 发送，Shift + Enter 换行"
            @keydown="handleKeydown"
          />
          <div class="flex items-center gap-2 px-3 pb-2.5 pt-1">
            <div
              class="flex shrink-0 items-center gap-1.5 whitespace-nowrap"
              title="检索范围：全部知识库=在所有知识库中检索；指定知识库=仅检索选中的知识库；不检索=只依靠通用能力回答"
            >
              <span class="shrink-0 text-xs text-slate-400">检索范围</span>
              <el-select v-model="scope" size="small" class="shrink-0" style="width: 120px">
                <el-option
                  v-for="option in scopeOptions"
                  :key="option.value"
                  :label="option.label"
                  :value="option.value"
                />
              </el-select>
            </div>
            <el-select
              v-if="scope === 'multiple'"
              v-model="selectedKbIds"
              size="small"
              multiple
              collapse-tags
              :max-collapse-tags="1"
              placeholder="选择知识库"
              class="max-w-[180px] min-w-[120px] flex-1"
            >
              <el-option
                v-for="kb in knowledgeStore.items"
                :key="kb.id"
                :label="kb.name"
                :value="kb.id"
              />
            </el-select>
            <div
              class="flex shrink-0 items-center gap-1.5 whitespace-nowrap"
              title="检索强度：快速=仅向量检索；均衡=向量检索+重排；深度=查询改写+混合检索"
            >
              <span class="shrink-0 text-xs text-slate-400">检索强度</span>
              <el-select v-model="mode" size="small" class="shrink-0" style="width: 92px">
                <el-option
                  v-for="option in modeOptions"
                  :key="option.value"
                  :label="option.label"
                  :value="option.value"
                />
              </el-select>
            </div>

            <div class="flex-1" />
            <span class="hidden text-xs text-slate-300 md:block">
              {{ streaming ? '回答生成中…' : 'Enter 发送' }}
            </span>
            <el-button
              v-if="streaming"
              circle
              type="warning"
              plain
              title="停止生成"
              @click="conversationStore.stopStreaming()"
            >
              <el-icon><VideoPause /></el-icon>
            </el-button>
            <el-button
              v-else
              type="primary"
              circle
              :disabled="!input.trim()"
              title="发送"
              @click="handleSend"
            >
              <el-icon><Promotion /></el-icon>
            </el-button>
          </div>
        </div>
        <p class="mt-2 text-center text-[11px] text-slate-300">
          回答由 AI 生成，请注意甄别内容准确性
        </p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.composer-input :deep(.el-textarea__inner) {
  border: none;
  box-shadow: none;
  background: transparent;
  padding: 12px 16px 2px;
  font-size: 14px;
  line-height: 1.6;
}

.composer-input :deep(.el-textarea__inner:focus) {
  box-shadow: none;
}

.markdown-body {
  word-break: break-word;
}
.markdown-body :deep(p) {
  margin: 0.6em 0;
}
.markdown-body :deep(h1),
.markdown-body :deep(h2),
.markdown-body :deep(h3),
.markdown-body :deep(h4),
.markdown-body :deep(h5),
.markdown-body :deep(h6) {
  margin: 1em 0 0.5em;
  font-weight: 600;
  line-height: 1.3;
  color: #1e293b;
}
.markdown-body :deep(h1) { font-size: 1.5em; }
.markdown-body :deep(h2) { font-size: 1.3em; }
.markdown-body :deep(h3) { font-size: 1.15em; }
.markdown-body :deep(h4),
.markdown-body :deep(h5),
.markdown-body :deep(h6) { font-size: 1em; }
.markdown-body :deep(ul),
.markdown-body :deep(ol) {
  margin: 0.6em 0;
  padding-left: 1.6em;
}
.markdown-body :deep(li) {
  margin: 0.25em 0;
}
.markdown-body :deep(blockquote) {
  margin: 0.8em 0;
  padding: 0.4em 1em;
  border-left: 3px solid #cbd5e1;
  background: #f8fafc;
  color: #475569;
}
.markdown-body :deep(pre) {
  margin: 0.8em 0;
  padding: 12px 14px;
  overflow-x: auto;
  border-radius: 10px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  font-size: 13px;
  line-height: 1.6;
}
.markdown-body :deep(code) {
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 0.9em;
}
.markdown-body :deep(:not(pre) > code) {
  padding: 0.15em 0.4em;
  border-radius: 4px;
  background: #f1f5f9;
  color: #db2777;
}
.markdown-body :deep(table) {
  width: 100%;
  margin: 0.8em 0;
  border-collapse: collapse;
  font-size: 0.92em;
}
.markdown-body :deep(th),
.markdown-body :deep(td) {
  border: 1px solid #e2e8f0;
  padding: 6px 10px;
  text-align: left;
}
.markdown-body :deep(th) {
  background: #f8fafc;
  font-weight: 600;
}
.markdown-body :deep(a) {
  color: #4f46e5;
  text-decoration: none;
}
.markdown-body :deep(a:hover) {
  text-decoration: underline;
}
.markdown-body :deep(hr) {
  margin: 1em 0;
  border: none;
  border-top: 1px solid #e2e8f0;
}
.markdown-body :deep(img) {
  max-width: 100%;
  border-radius: 8px;
}
</style>
