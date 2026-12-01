export interface User {
  id: number
  username: string | null
  phone: string | null
  has_password: boolean
}

export interface LoginResponse {
  access_token: string
  token_type: string
  user: User
}

export interface Conversation {
  id: string
  title: string | null
  title_status: string
  created_at: string
  updated_at: string
}

export type ChatRole = 'user' | 'assistant'

export type ChatScope = 'none' | 'single' | 'multiple' | 'all'

export type ChatMode = 'fast' | 'balanced' | 'extreme'

export interface SourceItem {
  knowledge_base_id: number
  knowledge_base_name: string
  document_id: number
  document_name: string
  chunk_index: number
  content: string
}

export interface ChatMessage {
  id?: number
  conversation_id?: string
  role: ChatRole
  content: string
  sources: SourceItem[] | null
  mode?: string | null
  created_at?: string
  pending?: boolean
  error?: boolean
}

export interface ChatRequest {
  conversation_id: string | null
  question: string
  scope: ChatScope
  knowledge_base_ids: number[]
  mode: ChatMode
}

export interface KnowledgeBase {
  id: number
  name: string
  description: string | null
  document_count: number
  created_at: string
  updated_at: string
}

export interface KnowledgeDocument {
  id: number
  knowledge_base_id: number
  name: string
  file_size: number
  file_type: string
  status: string
  chunk_count: number
  created_at: string
}
