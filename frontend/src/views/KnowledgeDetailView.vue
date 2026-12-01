<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import type { UploadRequestOptions } from 'element-plus'
import { ArrowLeft, Delete, Edit, FolderOpened, UploadFilled } from '@element-plus/icons-vue'
import {
  deleteDocument,
  listDocuments,
  renameDocument,
  uploadDocument,
} from '@/api/knowledge'
import { useKnowledgeStore } from '@/stores/knowledge'
import { useUserStore } from '@/stores/user'
import type { KnowledgeDocument } from '@/types'

const route = useRoute()
const router = useRouter()
const knowledgeStore = useKnowledgeStore()
const userStore = useUserStore()

const documents = ref<KnowledgeDocument[]>([])
const loading = ref(false)
const uploading = ref(false)

const knowledgeId = computed(() => {
  const id = Number(route.params.id)
  return Number.isFinite(id) && id > 0 ? id : null
})

const knowledge = computed(() =>
  knowledgeId.value === null ? undefined : knowledgeStore.findById(knowledgeId.value),
)

async function loadDocuments(): Promise<void> {
  if (knowledgeId.value === null) return
  loading.value = true
  try {
    documents.value = await listDocuments(knowledgeId.value)
  } catch {
    documents.value = []
  } finally {
    loading.value = false
  }
}

async function init(): Promise<void> {
  if (!userStore.isLoggedIn) {
    userStore.openLogin()
    return
  }
  if (!knowledgeStore.items.length) {
    await knowledgeStore.load()
  }
  await loadDocuments()
}

onMounted(init)

watch(
  () => route.params.id,
  async () => {
    await loadDocuments()
  },
)

async function handleUpload(options: UploadRequestOptions): Promise<void> {
  if (knowledgeId.value === null) return
  uploading.value = true
  try {
    await uploadDocument(knowledgeId.value, options.file)
    ElMessage.success('文档已上传并完成解析')
    await Promise.all([loadDocuments(), knowledgeStore.load()])
  } catch {
    // 错误提示已由拦截器处理
  } finally {
    uploading.value = false
  }
}

async function handleRename(doc: KnowledgeDocument): Promise<void> {
  if (knowledgeId.value === null) return
  let value = ''
  try {
    const result = await ElMessageBox.prompt('请输入新的文档名称', '重命名文档', {
      inputValue: doc.name,
      confirmButtonText: '保存',
      cancelButtonText: '取消',
      inputValidator: (input: string) => Boolean(input.trim()) || '名称不能为空',
    })
    value = result.value.trim()
  } catch {
    return
  }
  try {
    await renameDocument(knowledgeId.value, doc.id, value)
    ElMessage.success('已重命名')
    await loadDocuments()
  } catch {
    // 错误提示已由拦截器处理
  }
}

async function handleDelete(doc: KnowledgeDocument): Promise<void> {
  if (knowledgeId.value === null) return
  try {
    await ElMessageBox.confirm(`确定删除文档「${doc.name}」吗？`, '删除文档', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning',
    })
  } catch {
    return
  }
  try {
    await deleteDocument(knowledgeId.value, doc.id)
    ElMessage.success('已删除')
    await Promise.all([loadDocuments(), knowledgeStore.load()])
  } catch {
    // 错误提示已由拦截器处理
  }
}

function statusMeta(status: string): { label: string; type: 'success' | 'warning' | 'danger' | 'info' } {
  if (status === 'done') return { label: '已入库', type: 'success' }
  if (status === 'processing') return { label: '处理中', type: 'warning' }
  if (status === 'failed') return { label: '失败', type: 'danger' }
  return { label: status, type: 'info' }
}

function formatSize(bytes: number): string {
  if (!bytes) return '0 B'
  const units = ['B', 'KB', 'MB', 'GB']
  const index = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1)
  return `${(bytes / 1024 ** index).toFixed(index === 0 ? 0 : 1)} ${units[index]}`
}

function formatDate(value: string): string {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return ''
  const pad = (num: number) => String(num).padStart(2, '0')
  return `${date.getFullYear()}/${pad(date.getMonth() + 1)}/${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}`
}

function goBack(): void {
  router.push('/knowledge')
}
</script>

<template>
  <div class="flex h-full min-h-0 flex-col">
    <header class="flex h-16 shrink-0 items-center gap-3 border-b border-slate-100 px-6">
      <button
        class="flex h-8 w-8 items-center justify-center rounded-lg text-slate-400 transition hover:bg-slate-100 hover:text-slate-600"
        @click="goBack"
      >
        <el-icon :size="16"><ArrowLeft /></el-icon>
      </button>
      <div class="min-w-0">
        <h1 class="truncate text-sm font-medium text-slate-700">
          {{ knowledge?.name || '知识库详情' }}
        </h1>
        <p class="truncate text-xs text-slate-400">
          {{ knowledge?.description || '管理该知识库下的文档' }}
        </p>
      </div>
    </header>

    <div class="min-h-0 flex-1 overflow-y-auto p-6">
      <div class="mx-auto max-w-4xl">
        <el-upload
          drag
          :http-request="handleUpload"
          :show-file-list="false"
          :disabled="uploading || !userStore.isLoggedIn"
          accept=".pdf,.docx,.txt,.md,.markdown"
          class="kb-upload"
        >
          <el-icon class="el-icon--upload text-indigo-400">
            <UploadFilled />
          </el-icon>
          <div class="el-upload__text">
            <template v-if="uploading">文档上传解析中，请稍候…</template>
            <template v-else>拖拽文件到此处，或 <em>点击上传</em></template>
          </div>
          <template #tip>
            <div class="el-upload__tip">
              支持 PDF / Word（.docx）/ TXT / Markdown，上传后会自动切片并向量化
            </div>
          </template>
        </el-upload>

        <div class="mt-6 overflow-hidden rounded-2xl border border-slate-200">
          <div class="flex items-center justify-between border-b border-slate-100 bg-slate-50/60 px-4 py-2.5">
            <div class="flex items-center gap-2 text-xs font-medium text-slate-500">
              <el-icon><FolderOpened /></el-icon>
              文档列表
            </div>
            <span class="text-xs text-slate-400">{{ documents.length }} 个文档</span>
          </div>

          <div v-if="loading" class="py-12 text-center text-sm text-slate-400">
            正在加载文档…
          </div>
          <el-empty v-else-if="!documents.length" description="暂无文档，上传一个试试" :image-size="80" />
          <div v-else class="divide-y divide-slate-100">
            <div
              v-for="doc in documents"
              :key="doc.id"
              class="group flex items-center gap-3 px-4 py-3 transition hover:bg-slate-50/60"
            >
              <div class="min-w-0 flex-1">
                <p class="truncate text-sm text-slate-700">{{ doc.name }}</p>
                <p class="mt-0.5 text-xs text-slate-400">
                  {{ doc.file_type.toUpperCase() }} · {{ formatSize(doc.file_size) }} ·
                  {{ doc.chunk_count }} 个分块 · {{ formatDate(doc.created_at) }}
                </p>
              </div>

              <el-tag :type="statusMeta(doc.status).type" size="small" effect="light">
                {{ statusMeta(doc.status).label }}
              </el-tag>

              <div class="flex shrink-0 items-center gap-1 opacity-0 transition group-hover:opacity-100">
                <button
                  class="rounded p-1.5 text-slate-400 transition hover:bg-white hover:text-indigo-500"
                  title="重命名"
                  @click="handleRename(doc)"
                >
                  <el-icon :size="15"><Edit /></el-icon>
                </button>
                <button
                  class="rounded p-1.5 text-slate-400 transition hover:bg-white hover:text-rose-500"
                  title="删除"
                  @click="handleDelete(doc)"
                >
                  <el-icon :size="15"><Delete /></el-icon>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.kb-upload :deep(.el-upload-dragger) {
  border-radius: 16px;
  border-color: #e2e8f0;
  background: #f8fafc;
  padding: 28px 0;
}

.kb-upload :deep(.el-upload-dragger:hover) {
  border-color: #a5b4fc;
}
</style>
