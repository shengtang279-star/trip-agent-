import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { DeleteOutlined } from '@ant-design/icons'
import { message as antdMessage } from 'antd'
import { useLocation, useNavigate } from 'react-router-dom'

import {
  createRagConversation,
  deleteRagConversation,
  getRagConversationDetail,
  getRagConversations,
  streamRagAnswer
} from '@/service/request'
import type {
  RagAskContext,
  RagConversationDetail,
  RagConversationItem,
  RagConversationListResponse,
  RagCreateConversationResponse,
  RagMessage,
  RagStreamEvent
} from '@/types'
import { appLogger } from '@/utils/logger'
import { getRequestErrorMessage } from '@/utils/requestError'
import styles from './index.module.css'

const quickQuestions = [
  '第一次去北京怎么选区',
  '带老人出行要注意什么',
  '预算有限怎么安排',
  '这个季节适合怎么玩'
]

type RagRouteState = {
  ragContext?: {
    destination?: string
    tripDays?: number
    transportation?: string
    accommodation?: string
    preferences?: string[]
    extraInfo?: string
  }
}

// 把首页表单里的旅行信息整理成后端 RAG 接口可直接消费的结构。
const buildAskContext = (state?: RagRouteState): RagAskContext | undefined => {
  const ragContext = state?.ragContext
  if (!ragContext) {
    return undefined
  }

  return {
    city: ragContext.destination ?? '',
    trip_days: ragContext.tripDays ?? 0,
    transportation: ragContext.transportation ?? '',
    accommodation: ragContext.accommodation ?? '',
    preferences: ragContext.preferences ?? [],
    extra_info: ragContext.extraInfo ?? ''
  }
}

const moveConversationToTop = (
  list: RagConversationItem[],
  target: RagConversationItem
) => {
  const next = list.filter((item) => item.id !== target.id)
  return [target, ...next]
}

export const Rag = () => {
  const navigate = useNavigate()
  const location = useLocation()
  const routeState = location.state as RagRouteState | undefined
  const askContext = useMemo(() => buildAskContext(routeState), [routeState])

  const [conversationList, setConversationList] = useState<RagConversationItem[]>([])
  // 当前选中的会话详情，包含完整消息列表和状态等信息。切换会话时更新它来刷新界面。
  const [currentConversation, setCurrentConversation] = useState<RagConversationDetail | null>(null)
  // 当前会话 ID，作为当前会话的唯一标识，切换会话时更新它来触发相关逻辑。
  const [currentConversationId, setCurrentConversationId] = useState<string>('')
  // 输入框内容
  const [inputValue, setInputValue] = useState<string>('')
  // 是否正在提交问题，控制发送按钮状态，避免重复提交和状态冲突。
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false)
  const [isBootstrapping, setIsBootstrapping] = useState<boolean>(true)
  const [deletingConversationId, setDeletingConversationId] = useState<string>('')

  const chatListRef = useRef<HTMLDivElement | null>(null)

  // 新消息进来后自动滚到列表底部，避免流式回答被截断。
  const scrollToBottom = useCallback(() => {
    if (chatListRef.current) {
      chatListRef.current.scrollTop = chatListRef.current.scrollHeight
    }
  }, [])

  // 每次当前会话的消息列表长度变化时滚到底部，确保最新消息可见。
  useEffect(() => {
    scrollToBottom()
  }, [currentConversation?.messages.length, scrollToBottom])

  // 切换会话时重新拉取完整消息，恢复该会话自己的上下文。
  const loadConversationDetail = useCallback(async (conversationId: string) => {
    const detail = await getRagConversationDetail(conversationId)
    if (!detail.success || !detail.data) {
      antdMessage.error(detail.message || '加载会话失败')
      return
    }

    setCurrentConversationId(conversationId)
    setCurrentConversation(detail.data)
    scrollToBottom()
  }, [scrollToBottom])

  // 没有可用会话时，自动创建一个空会话并立刻选中它。
  const createConversationAndSelect = useCallback(async (): Promise<string | null> => {
    const result: RagCreateConversationResponse = await createRagConversation({ title: '新建对话' })
    if (!result.success || !result.data) {
      antdMessage.error(result.message || '创建会话失败')
      return null
    }

    setConversationList((prev) => [result.data as RagConversationItem, ...prev])
    setCurrentConversationId(result.data.id)
    setCurrentConversation({
      id: result.data.id,
      title: result.data.title,
      status: 'idle',
      summary: '',
      messages: []
    })
    return result.data.id
  }, [])

  useEffect(() => {
    // 首次进入页面：先恢复历史会话；没有历史时再创建默认会话。
    const bootstrap = async () => {
      setIsBootstrapping(true)
      try {
        const result: RagConversationListResponse = await getRagConversations()
        if (!result.success) {
          antdMessage.error(result.message || '加载会话列表失败')
          return
        }

        setConversationList(result.data)
        // 恢复第一个会话的详情，作为默认选中态。注意：这里不直接 setCurrentConversationId，因为它会触发 useEffect 导致重复请求。
        if (result.data.length > 0) {
          await loadConversationDetail(result.data[0].id)
        } else {
          await createConversationAndSelect()
        }
      } catch (error) {
        appLogger.error('bootstrap rag failed:', error)
        antdMessage.error(getRequestErrorMessage(error, 'RAG 助手初始化失败'))
      } finally {
        setIsBootstrapping(false)
      }
    }

    void bootstrap()
  }, [createConversationAndSelect, loadConversationDetail])

  // 创建会话时直接选中它，避免用户还要额外点击一次才能使用。
  const handleCreateConversation = async () => {
    try {
      await createConversationAndSelect()
    } catch (error) {
      appLogger.error('create conversation failed:', error)
      antdMessage.error(getRequestErrorMessage(error, '创建会话失败'))
    }
  }

  const handleSelectConversation = async (conversationId: string) => {
    if (conversationId === currentConversationId) {
      return
    }

    try {
      await loadConversationDetail(conversationId)
    } catch (error) {
      appLogger.error('load conversation failed:', error)
      antdMessage.error(getRequestErrorMessage(error, '加载会话失败'))
    }
  }

  // 删除会话要同时处理列表和当前选中态，避免 UI 留下失效引用。
  const handleDeleteConversation = async (
    event: React.MouseEvent<HTMLButtonElement>,
    conversationId: string
  ) => {
    event.stopPropagation()

    const targetConversation = conversationList.find((item) => item.id === conversationId)
    if (!targetConversation) {
      return
    }

    if (!window.confirm(`确定删除对话“${targetConversation.title}”吗？`)) {
      return
    }

    try {
      setDeletingConversationId(conversationId)
      const result = await deleteRagConversation(conversationId)
      if (!result.success) {
        antdMessage.error(result.message || '删除会话失败')
        return
      }

      const nextConversationList = conversationList.filter((item) => item.id !== conversationId)
      setConversationList(nextConversationList)

      if (conversationId === currentConversationId) {
        setCurrentConversation(null)
        setCurrentConversationId('')

        const nextConversation = nextConversationList[0]
        if (nextConversation) {
          await loadConversationDetail(nextConversation.id)
        } else {
          await createConversationAndSelect()
        }
      }

      antdMessage.success('删除会话成功')
    } catch (error) {
      appLogger.error('delete conversation failed:', error)
      antdMessage.error(getRequestErrorMessage(error, '删除会话失败'))
    } finally {
      setDeletingConversationId('')
    }
  }

  // 后端通过 SSE 分三段推送：start / delta / done / error，这里逐个映射到前端状态。
  const applyStreamEvent = (event: RagStreamEvent) => {
    if (event.type === 'start') {
      setCurrentConversation((prev) => {
        // 确定当前存在会话对象
        if (!prev) {
          return null
        }

        return {
          ...prev,
          status: 'asking',
          messages: [...prev.messages, event.userMessage, event.assistantMessage]
        }
      })
      scrollToBottom()
      return
    }

    if (event.type === 'delta') {
      setCurrentConversation((prev) => {
        if (!prev || prev.messages.length === 0) {
          return prev
        }

        const messages: RagMessage[] = [...prev.messages]
        const lastMessage: RagMessage = messages[messages.length - 1]
        messages[messages.length - 1] = {
          ...lastMessage,
          content: `${lastMessage.content}${event.content}`
        }

        return {
          ...prev,
          messages
        }
      })
      scrollToBottom()
      return
    }

    if (event.type === 'done') {
      setCurrentConversation((prev) => {
        if (!prev) {
          return prev
        }

        const messages: RagMessage[] = [...prev.messages]
        if (messages.length > 0) {
          messages[messages.length - 1] = event.assistantMessage
        }

        return {
          ...prev,
          title: event.conversation.title,
          status: 'done',
          messages
        }
      })

      setConversationList((prev) => moveConversationToTop(prev, {
        ...event.conversation,
        active: true
      }))
      scrollToBottom()
      return
    }

    if (event.type === 'error') {
      setCurrentConversation((prev) => {
        if (!prev) {
          return prev
        }

        const messages: RagMessage[] = [...prev.messages]
        const lastMessage = messages[messages.length - 1]
        if (lastMessage && lastMessage.role === 'assistant' && !lastMessage.content) {
          messages.pop()
        }

        return {
          ...prev,
          status: 'idle',
          messages
        }
      })
      antdMessage.error(event.message)
    }
  }

  // 发送问题时，如果没有当前会话就先创建，再把消息流交给 SSE 处理。
  const handleSend = async () => {
    // 输入校验：禁止发送空问题，避免浪费一个会话机会和一轮无效的 SSE 连接。
    const question = inputValue.trim()
    if (!question) {
      antdMessage.warning('请输入问题')
      return
    }

    try {
      setIsSubmitting(true)
      let conversationId = currentConversationId
      if (!conversationId) {
        // 没有会话时先创建一个默认会话并选中它，拿到会话 ID 后再发送问题。
        conversationId = await createConversationAndSelect() ?? ''
      }

      if (!conversationId) {
        return
      }

      setInputValue('')
      await streamRagAnswer(
        {
          conversation_id: conversationId,
          question,
          context: askContext
        },
        {
          onEvent: applyStreamEvent
        }
      )
    } catch (error) {
      appLogger.error('stream rag failed:', error)
      antdMessage.error(getRequestErrorMessage(error, '发送问题失败'))
      setCurrentConversation((prev) => prev ? { ...prev, status: 'idle' } : prev)
    } finally {
      setIsSubmitting(false)
    }
  }

  const statusText = currentConversation?.status === 'asking'
    ? '回答中'
    : currentConversation?.status === 'done'
      ? '已完成'
      : '待提问'

  return (
    <div className={styles.page}>
      <div className={styles.backgroundDecor}>
        <div className={`${styles.circle} ${styles.circleOne}`} />
        <div className={`${styles.circle} ${styles.circleTwo}`} />
        <div className={`${styles.circle} ${styles.circleThree}`} />
      </div>

      <header className={styles.header}>
        <div>
          <p className={styles.kicker}>RAG ASSISTANT</p>
          <h1 className={styles.title}>旅行问答助手</h1>
          <p className={styles.subtitle}>
            先把问题问清楚，再去正式生成路线和行程。这个页面保留会话记录，并且会流式输出回答。
          </p>
        </div>

        <div className={styles.headerActions}>
          <button type="button" className={styles.secondaryButton} onClick={() => navigate('/trip')}>
            返回规划页
          </button>
        </div>
      </header>

      <main className={styles.layout}>
        <aside className={styles.sidebar}>
          <div className={styles.sidebarHeader}>
            <div>
              <p className={styles.panelLabel}>会话管理</p>
              <h2>历史对话</h2>
            </div>
            <button type="button" className={styles.newChatButton} onClick={handleCreateConversation}>
              + 新建对话
            </button>
          </div>

          <div className={styles.conversationList}>
            {conversationList.map((conversation) => (
              <div
                key={conversation.id}
                role="button"
                tabIndex={0}
                className={`${styles.conversationItem} ${conversation.id === currentConversationId ? styles.conversationItemActive : ''}`}
                onClick={() => handleSelectConversation(conversation.id)}
                onKeyDown={(event) => {
                  if (event.key === 'Enter' || event.key === ' ') {
                    event.preventDefault()
                    void handleSelectConversation(conversation.id)
                  }
                }}
              >
                <button
                  type="button"
                  className={styles.deleteConversationButton}
                  onClick={(event) => void handleDeleteConversation(event, conversation.id)}
                  disabled={deletingConversationId === conversation.id}
                  aria-label="删除对话"
                  title="删除对话"
                >
                  <DeleteOutlined />
                </button>
                <div className={styles.conversationTop}>
                  <strong>{conversation.title}</strong>
                  <span>{conversation.updatedAt}</span>
                </div>
                <p>{conversation.preview || '暂无消息'}</p>
              </div>
            ))}
          </div>

          <div className={styles.sidebarFooter}>
            <p className={styles.sidebarHint}>建议按城市或旅行主题新建对话，避免不同问题混在一起。</p>
          </div>
        </aside>

        <section className={styles.chatPanel}>
          <div className={styles.chatHeader}>
            <div>
              <p className={styles.panelLabel}>当前会话</p>
              <h2>{currentConversation?.title || '新建对话'}</h2>
            </div>
            <span className={styles.status}>{statusText}</span>
          </div>

          <div className={styles.chatList} ref={chatListRef}>
            {isBootstrapping ? (
              <div className={styles.emptyState}>
                <p className={styles.emptyText}>正在加载会话...</p>
              </div>
            ) : currentConversation?.messages.length ? (
              <div className={styles.messageList}>
                {currentConversation.messages.map((item: RagMessage) => (
                  <div
                    key={item.id}
                    className={`${styles.messageItem} ${item.role === 'user' ? styles.messageUser : styles.messageAssistant}`}
                  >
                    <span className={styles.messageMeta}>
                      {item.role === 'user' ? '你' : 'RAG 助手'}
                    </span>
                    <div className={styles.messageBubble}>
                      <p>{item.content || '...'}</p>
                      {item.references?.length ? (
                        <div className={styles.messageReferences}>
                          {item.references.map((reference) => (
                            <span key={reference}>{reference}</span>
                          ))}
                        </div>
                      ) : null}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className={styles.emptyState}>
                <p className={styles.emptyText}>这里会实时显示当前会话的流式回答。</p>
              </div>
            )}
          </div>

          <div className={styles.quickSection}>
            <p className={styles.quickLabel}>推荐问题</p>
            <div className={styles.quickRow}>
              {quickQuestions.map((question) => (
                <button
                  key={question}
                  type="button"
                  className={styles.quickChip}
                  onClick={() => setInputValue(question)}
                >
                  {question}
                </button>
              ))}
            </div>
          </div>

          <div className={styles.inputBox}>
            <textarea
              className={styles.input}
              rows={3}
              placeholder="请输入你的问题，例如：第一次去杭州，适合住哪一片？"
              value={inputValue}
              onChange={(event) => setInputValue(event.target.value)}
            />
            <div className={styles.inputActions}>
              <span className={styles.tips}>建议带上城市、天数、预算、出行人群等信息</span>
              <button
                type="button"
                className={styles.sendButton}
                onClick={handleSend}
                /* 提交中或正在加载会话时禁用发送按钮，避免重复提交和状态冲突 */
                disabled={isSubmitting || isBootstrapping}
              >
                {isSubmitting ? '回答中...' : '发送问题'}
              </button>
            </div>
          </div>
        </section>
      </main>
    </div>
  )
}

export default Rag
