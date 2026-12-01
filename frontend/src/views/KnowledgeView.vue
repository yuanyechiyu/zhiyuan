<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Collection, Delete, Edit, FolderOpened, MoreFilled, Plus } from '@element-plus/icons-vue'
import { useKnowledgeStore } from '@/stores/knowledge'
import { useUserStore } from '@/stores/user'
import type { KnowledgeBase } from '@/types'

const router = useRouter()
const knowledgeStore = useKnowledgeStore()
const userStore = useUserStore()

const dialogVisible = ref(false)
const submitting = ref(false)
const editingId = ref<number | null>(null)
const form = reactive({ name: '', description: '' })

const dialogTitle = ref('新建知识库')

onMounted(() => {
  if (userStore.isLoggedIn) {
    void knowledgeStore.load()
  }
})

function openCreate(): void {
  editingId.value = null
  dialogTitle.value = '新建知识库'
  form.name = ''
  form.description = ''
  dialogVisible.value = true
}

function openEdit(kb: KnowledgeBase): void {
  editingId.value = kb.id
  dialogTitle.value = '编辑知识库'
  form.name = kb.name
  form.description = kb.description ?? ''
  dialogVisible.value = true
}

async function handleSubmit(): Promise<void> {
  if (!form.name.trim()) {
    ElMessage.warning('请输入知识库名称')
    return
  }
  submitting.value = true
  try {
    if (editingId.value === null) {
      await knowledgeStore.create({
        name: form.name.trim(),
        description: form.description.trim() || null,
      })
      ElMessage.success('知识库已创建')
    } else {
      await knowledgeStore.update(editingId.value, {
        name: form.name.trim(),
        description: form.description.trim() || null,
      })
      ElMessage.success('知识库已更新')
    }
    dialogVisible.value = false
  } catch {
    // 错误提示已由拦截器处理
  } finally {
    submitting.value = false
  }
}

async function handleRemove(kb: KnowledgeBase): Promise<void> {
  try {
    await ElMessageBox.confirm(
      `确定删除知识库「${kb.name}」吗？其中的文档也会一并删除。`,
      '删除知识库',
      { confirmButtonText: '删除', cancelButtonText: '取消', type: 'warning' },
    )
  } catch {
    return
  }
  try {
    await knowledgeStore.remove(kb.id)
    ElMessage.success('知识库已删除')
  } catch {
    // 错误提示已由拦截器处理
  }
}

function openDetail(kb: KnowledgeBase): void {
  router.push(`/knowledge/${kb.id}`)
}

function formatDate(value: string): string {
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return ''
  return `${date.getFullYear()}/${date.getMonth() + 1}/${date.getDate()}`
}
</script>

<template>
  <div class="flex h-full min-h-0 flex-col">
    <header class="flex h-16 shrink-0 items-center justify-between border-b border-slate-100 px-6">
      <div>
        <h1 class="text-sm font-medium text-slate-700">知识库</h1>
      </div>
      <el-button
        v-if="userStore.isLoggedIn"
        type="primary"
        :icon="Plus"
        size="small"
        @click="openCreate"
      >
        新建知识库
      </el-button>
    </header>

    <div class="min-h-0 flex-1 overflow-y-auto p-6">
      <div
        v-if="!userStore.isLoggedIn"
        class="flex h-full flex-col items-center justify-center text-center"
      >
        <div class="flex h-14 w-14 items-center justify-center rounded-2xl bg-slate-100 text-slate-400">
          <el-icon :size="26"><Collection /></el-icon>
        </div>
        <p class="mt-4 text-sm text-slate-500">登录后可创建和管理知识库</p>
        <el-button type="primary" class="mt-4" @click="userStore.openLogin()">去登录</el-button>
      </div>

      <div
        v-else-if="knowledgeStore.loading && !knowledgeStore.items.length"
        class="flex h-full items-center justify-center text-sm text-slate-400"
      >
        正在加载知识库…
      </div>

      <div v-else-if="!knowledgeStore.items.length" class="flex h-full flex-col items-center justify-center">
        <div class="flex h-14 w-14 items-center justify-center rounded-2xl bg-indigo-50 text-indigo-500">
          <el-icon :size="26"><FolderOpened /></el-icon>
        </div>
        <p class="mt-4 text-sm text-slate-500">还没有知识库，创建一个开始上传文档吧</p>
        <el-button type="primary" class="mt-4" :icon="Plus" @click="openCreate">
          新建知识库
        </el-button>
      </div>

      <div v-else class="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-3">
        <div
          v-for="kb in knowledgeStore.items"
          :key="kb.id"
          class="group cursor-pointer rounded-2xl border border-slate-200 bg-white p-5 transition hover:-translate-y-0.5 hover:border-indigo-200 hover:shadow-lg hover:shadow-indigo-100/60"
          @click="openDetail(kb)"
        >
          <div class="flex items-start justify-between">
            <div
              class="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-50 text-indigo-500"
            >
              <el-icon :size="20"><FolderOpened /></el-icon>
            </div>
            <el-dropdown trigger="click" @click.stop>
              <button
                class="rounded p-1 text-slate-300 transition hover:bg-slate-100 hover:text-slate-500"
                @click.stop
              >
                <el-icon :size="16"><MoreFilled /></el-icon>
              </button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item :icon="Edit" @click="openEdit(kb)">编辑</el-dropdown-item>
                  <el-dropdown-item :icon="Delete" divided @click="handleRemove(kb)">
                    删除
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>

          <h3 class="mt-4 truncate text-base font-medium text-slate-800">{{ kb.name }}</h3>
          <p class="mt-1 line-clamp-2 min-h-10 text-sm leading-5 text-slate-400">
            {{ kb.description || '暂无描述' }}
          </p>

          <div class="mt-4 flex items-center justify-between border-t border-slate-100 pt-3 text-xs text-slate-400">
            <span>{{ kb.document_count }} 个文档</span>
            <span>{{ formatDate(kb.updated_at) }}</span>
          </div>
        </div>
      </div>
    </div>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="460px" align-center>
      <el-form label-position="top">
        <el-form-item label="知识库名称">
          <el-input v-model="form.name" maxlength="128" placeholder="例如：产品需求文档" />
        </el-form-item>
        <el-form-item label="描述（选填）">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="3"
            placeholder="简单描述这个知识库的内容"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">
          {{ editingId === null ? '创建' : '保存' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>
