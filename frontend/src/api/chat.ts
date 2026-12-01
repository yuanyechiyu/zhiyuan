import http, { getToken } from './http'
import type {
  ChatMessage,
  ChatRequest,
  ChatScope,
  ChatMode,
  Conversation,
  SourceItem,
} from '@/types'

const STREAM_URL = '/api/v1/chat/stream'

export async function listConversations(): Promise<Conversation[]> {
  const { data } = await http.get<Conversation[]>('/chat/conversations')
  return data
}

export async function listMessages(conversationId: string): Promise<ChatMessage[]> {
  const { data } = await http.get<ChatMessage[]>(
    `/chat/conversations/${conversationId}/messages`,
  )
  return data
}

export async function deleteConversation(conversationId: string): Promise<void> {
  await http.delete(`/chat/conversations/${conversationId}`)
}

export class StreamError extends Error {
  status: number

  constructor(status: number, message: string) {
    super(message)
    this.name = 'StreamError'
    this.status = status
  }
}

export interface StreamHandlers {
  onMeta?: (data: { conversation_id: string; scope: ChatScope; mode: ChatMode }) => void
  onDelta?: (content: string) => void
  onSources?: (data: { sources: SourceItem[]; conversation_id: string }) => void
  onDone?: (data: { conversation_id: string }) => void
}

/**
 * 通过 fetch 消费后端 SSE 流（EventSource 不支持 POST 与自定义请求头）
 */
export async function streamChat(
  payload: ChatRequest,
  handlers: StreamHandlers,
  signal?: AbortSignal,
): Promise<void> {
  const token = getToken()
  const response = await fetch(STREAM_URL, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Accept: 'text/event-stream',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify(payload),
    signal,
  })

  if (!response.ok) {
    let message = `请求失败（${response.status}）`
    try {
      const data = (await response.json()) as { detail?: unknown }
      if (typeof data.detail === 'string') {
        message = data.detail
      }
    } catch {
      // 响应体不是 JSON 时使用默认提示
    }
    throw new StreamError(response.status, message)
  }

  if (!response.body) {
    throw new StreamError(500, '浏览器不支持流式响应')
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  const dispatch = (rawEvent: string) => {
    let event = 'message'
    const dataLines: string[] = []

    for (const line of rawEvent.split('\n')) {
      if (!line || line.startsWith(':')) continue
      if (line.startsWith('event:')) {
        event = line.slice(6).trim()
      } else if (line.startsWith('data:')) {
        dataLines.push(line.slice(5).trimStart())
      }
    }

    if (dataLines.length === 0) return

    let data: unknown
    try {
      data = JSON.parse(dataLines.join('\n'))
    } catch {
      return
    }

    switch (event) {
      case 'meta':
        handlers.onMeta?.(data as { conversation_id: string; scope: ChatScope; mode: ChatMode })
        break
      case 'delta':
        handlers.onDelta?.((data as { content: string }).content)
        break
      case 'sources':
        handlers.onSources?.(
          data as { sources: SourceItem[]; conversation_id: string },
        )
        break
      case 'done':
        handlers.onDone?.(data as { conversation_id: string })
        break
      case 'error':
        throw new StreamError(500, (data as { message?: string }).message ?? '生成失败')
      default:
        break
    }
  }

  try {
    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      buffer += decoder.decode(value, { stream: true }).replace(/\r\n/g, '\n')

      let boundary = buffer.indexOf('\n\n')
      while (boundary !== -1) {
        const rawEvent = buffer.slice(0, boundary)
        buffer = buffer.slice(boundary + 2)
        dispatch(rawEvent)
        boundary = buffer.indexOf('\n\n')
      }
    }
  } finally {
    reader.releaseLock()
  }
}
