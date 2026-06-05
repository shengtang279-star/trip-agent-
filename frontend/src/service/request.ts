import request, { API_BASE_URL } from './api'
import { clearAccessToken, getAccessToken } from '@/utils/authToken'
import { readFetchErrorMessage } from '@/utils/requestError'
import type { 
  RoutePlanRequest, 
  RoutePlanResponse, 
  TripPlan, 
  TripPlanResponse, 
  ExportTripPlanData,
  LoginData,
  SetPasswordResponse,
  RagConversationListResponse,
  RagConversationDetailResponse,
  RagDeleteConversationResponse,
  RagCreateConversationRequest,
  RagCreateConversationResponse,
  RagAskRequest,
  RagStreamEvent,
 } from '../types'


export const submitTripPlan = async (tripPlan: TripPlan): Promise<TripPlanResponse> => {
  const response = await request.post<TripPlanResponse>('/trip', tripPlan)
  return response.data
}

export const routePlan = async (date: RoutePlanRequest): Promise<RoutePlanResponse> => {
  const response = await request.post<RoutePlanResponse>('/route', date)
  return response.data
}

export const exportPlan = async (data: ExportTripPlanData): Promise<Blob> => {
  const response = await request.post('/export', data,{
    // 设置 responseType 为 'blob'，以便正确处理二进制数据（PDF 文件）
    responseType: 'blob'
  })
  return response.data
}

export const register = async (data: LoginData) => {
  const response = await request.post('/register', data)
  return response.data
}

export const login = async (data: LoginData) => {
  const response = await request.post('/login', data)
  return response.data
}

export const setPassword = async (
  data: { oldPassword: string; newPassword: string; confirmNewPassword: string }): Promise<SetPasswordResponse> => {

  const response = await request.post<SetPasswordResponse>('/setPassword', data)
  return response.data
}

// 创建 RAG 对话
export const createRagConversation = async (
  data: RagCreateConversationRequest
): Promise<RagCreateConversationResponse> => {
  const response = await request.post<RagCreateConversationResponse>('/rag/conversation', data)
  return response.data
}

// 获取 RAG 对话列表（仅包含对话元信息，不包含消息详情）
export const getRagConversations = async (): Promise<RagConversationListResponse> => {
  const response = await request.get<RagConversationListResponse>('/rag/conversations')
  return response.data
}

// 获取 RAG 对话详情（包含消息列表）
export const getRagConversationDetail = async (
  conversationId: string
): Promise<RagConversationDetailResponse> => {
  const response = await request.get<RagConversationDetailResponse>(`/rag/conversation/${conversationId}`)
  return response.data
}

// 删除 RAG 对话
export const deleteRagConversation = async (
  conversationId: string
): Promise<RagDeleteConversationResponse> => {
  const response = await request.delete<RagDeleteConversationResponse>(`/rag/conversation/${conversationId}`)
  return response.data
}

// 注意：RAG 问答接口需要特殊处理，因为它是一个流式接口，后端会持续发送多条消息（SSE）来模拟对话过程中的多轮交互。
export const streamRagAnswer = async (
  payload: RagAskRequest,
  handlers: {
    onEvent: (event: RagStreamEvent) => void
  }
) => {
  // RAG 问答走原生 fetch + SSE。
  // 这里不用 axios，是因为浏览器原生 ReadableStream 更适合逐段消费流式文本。
  const token = getAccessToken()
  const response = await fetch(`${API_BASE_URL}/rag/ask`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {})
    },
    body: JSON.stringify(payload)
  })

  if (response.status === 401) {
    clearAccessToken()
    window.location.href = '/'
    return
  }

  if (!response.ok || !response.body) {
    throw new Error(await readFetchErrorMessage(response, '流式请求失败'))
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder('utf-8')
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) {
      break
    }

    buffer += decoder.decode(value, { stream: true })
    const chunks = buffer.split('\n\n')
    buffer = chunks.pop() ?? ''

    for (const chunk of chunks) {
      // 后端每个 SSE 事件都是一段 `data: {...}`，这里逐条解析再回调给页面状态层。
      const line = chunk
        .split('\n')
        .find((item) => item.startsWith('data: '))

      if (!line) {
        continue
      }

      const raw = line.slice(6)
      if (!raw) {
        continue
      }

      handlers.onEvent(JSON.parse(raw) as RagStreamEvent)
    }
  }
}
