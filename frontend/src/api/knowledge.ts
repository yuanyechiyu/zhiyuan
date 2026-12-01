import http from './http'
import type { KnowledgeBase, KnowledgeDocument } from '@/types'

export async function listKnowledgeBases(): Promise<KnowledgeBase[]> {
  const { data } = await http.get<KnowledgeBase[]>('/knowledge')
  return data
}

export async function createKnowledgeBase(payload: {
  name: string
  description?: string | null
}): Promise<KnowledgeBase> {
  const { data } = await http.post<KnowledgeBase>('/knowledge', payload)
  return data
}

export async function updateKnowledgeBase(
  id: number,
  payload: { name?: string; description?: string | null },
): Promise<KnowledgeBase> {
  const { data } = await http.put<KnowledgeBase>(`/knowledge/${id}`, payload)
  return data
}

export async function deleteKnowledgeBase(id: number): Promise<void> {
  await http.delete(`/knowledge/${id}`)
}

export async function listDocuments(knowledgeBaseId: number): Promise<KnowledgeDocument[]> {
  const { data } = await http.get<KnowledgeDocument[]>(`/knowledge/${knowledgeBaseId}/documents`)
  return data
}

export async function uploadDocument(
  knowledgeBaseId: number,
  file: File,
): Promise<KnowledgeDocument> {
  const form = new FormData()
  form.append('file', file)
  const { data } = await http.post<KnowledgeDocument>(
    `/knowledge/${knowledgeBaseId}/documents`,
    form,
  )
  return data
}

export async function renameDocument(
  knowledgeBaseId: number,
  documentId: number,
  name: string,
): Promise<KnowledgeDocument> {
  const { data } = await http.patch<KnowledgeDocument>(
    `/knowledge/${knowledgeBaseId}/documents/${documentId}`,
    { name },
  )
  return data
}

export async function deleteDocument(
  knowledgeBaseId: number,
  documentId: number,
): Promise<void> {
  await http.delete(`/knowledge/${knowledgeBaseId}/documents/${documentId}`)
}
