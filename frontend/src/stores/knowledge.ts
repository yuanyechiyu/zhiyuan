import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import {
  createKnowledgeBase,
  deleteKnowledgeBase,
  listKnowledgeBases,
  updateKnowledgeBase,
} from '@/api/knowledge'
import { getToken } from '@/api/http'
import type { KnowledgeBase } from '@/types'

export const useKnowledgeStore = defineStore('knowledge', () => {
  const items = ref<KnowledgeBase[]>([])
  const loading = ref(false)

  const total = computed(() => items.value.length)

  async function load(): Promise<void> {
    if (!getToken()) {
      items.value = []
      return
    }
    loading.value = true
    try {
      items.value = await listKnowledgeBases()
    } catch {
      // 错误提示已由 axios 拦截器统一处理
    } finally {
      loading.value = false
    }
  }

  async function create(payload: {
    name: string
    description?: string | null
  }): Promise<KnowledgeBase> {
    const created = await createKnowledgeBase(payload)
    await load()
    return created
  }

  async function update(
    id: number,
    payload: { name?: string; description?: string | null },
  ): Promise<KnowledgeBase> {
    const updated = await updateKnowledgeBase(id, payload)
    await load()
    return updated
  }

  async function remove(id: number): Promise<void> {
    await deleteKnowledgeBase(id)
    items.value = items.value.filter((item) => item.id !== id)
  }

  function findById(id: number): KnowledgeBase | undefined {
    return items.value.find((item) => item.id === id)
  }

  function reset(): void {
    items.value = []
    loading.value = false
  }

  return {
    items,
    loading,
    total,
    load,
    create,
    update,
    remove,
    findById,
    reset,
  }
})
