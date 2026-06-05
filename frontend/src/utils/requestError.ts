import { isAxiosError } from 'axios'

type ApiErrorPayload = {
  message?: unknown
  detail?: unknown
}

const readPayloadMessage = (payload: unknown): string | null => {
  if (!payload) {
    return null
  }

  if (typeof payload === 'string') {
    return payload
  }

  if (typeof payload !== 'object') {
    return null
  }

  const data = payload as ApiErrorPayload
  if (typeof data.message === 'string' && data.message.trim()) {
    return data.message
  }

  if (typeof data.detail === 'string' && data.detail.trim()) {
    return data.detail
  }

  return null
}

// 统一解析 axios / fetch / 普通 Error，页面只需要传入业务兜底文案。
export const getRequestErrorMessage = (error: unknown, fallback: string): string => {
  if (isAxiosError(error)) {
    return readPayloadMessage(error.response?.data) ?? error.message ?? fallback
  }

  if (error instanceof Error && error.message.trim()) {
    return error.message
  }

  return fallback
}

export const readFetchErrorMessage = async (
  response: Response,
  fallback: string
): Promise<string> => {
  try {
    const contentType = response.headers.get('content-type') ?? ''
    if (contentType.includes('application/json')) {
      return readPayloadMessage(await response.json()) ?? fallback
    }

    return readPayloadMessage(await response.text()) ?? fallback
  } catch {
    return fallback
  }
}
