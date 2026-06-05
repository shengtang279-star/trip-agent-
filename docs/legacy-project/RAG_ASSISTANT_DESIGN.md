# RAG 助手设计说明

更新时间：2026-05-18

## 1. 定位

这个项目里的 RAG 助手，不参与最终景点、酒店、路线的实时决策。

它的职责只有一层：

1. 在用户正式生成行程之前，先做“规划前问答”。
2. 帮用户想清楚住哪、怎么玩、预算怎么分。
3. 帮用户把问题整理得更适合后续主流程使用。

一句话：

`RAG 负责建议，MCP 负责真实数据，路线服务负责最终可执行结果。`

所以它不是 `/trip` 的替代品，而是 `/trip` 之前的前置助手。

---

## 2. 当前页面结构

你现在已经做出的静态页面，本质上是一个“会话式问答页”，不是简单卡片页。

当前页面结构：

1. 左侧 `历史对话列表`
2. 左侧顶部 `新建对话` 按钮
3. 右侧 `当前会话`
4. 右侧中部 `消息区`
5. 右侧底部 `推荐问题 + 输入框 + 发送按钮`

这意味着后面正式写代码时，前后端都必须按“多会话聊天”模型设计，而不是单次问答模型。

---

## 3. 产品边界

### 3.1 RAG 负责什么

1. 给出住宿区域建议。
2. 给出预算分配建议。
3. 给出季节、天气、老人、亲子等场景建议。
4. 帮用户整理问题重点。
5. 给后续主规划表单提供上下文参考。

### 3.2 RAG 不负责什么

1. 不负责最终景点清单。
2. 不负责实时酒店价格。
3. 不负责精确距离和通勤时间。
4. 不负责最终路线。
5. 不负责替代 `/trip`、`/route`、`/export`。

如果 RAG 的建议和 MCP 查询结果冲突，以 MCP 和路线服务为准。

---

## 4. 前端需要的数据

按照当前静态页面，前端至少需要 5 类数据。

### 4.1 会话列表数据

用于左侧“历史对话”列表。

```ts
export interface RagConversationItem {
  id: string
  title: string
  preview: string
  updatedAt: string
  active?: boolean
}
```

字段说明：

1. `id`
   用于区分不同会话，也是后续请求后端时的 `conversation_id`。
2. `title`
   当前会话标题，例如“北京 3 天带父母”。
3. `preview`
   左侧列表里的摘要，一般取最后一条用户问题或最后一轮问答摘要。
4. `updatedAt`
   列表显示时间，例如“刚刚”“10 分钟前”“昨天”。
5. `active`
   当前是否被选中。这个字段是前端 UI 状态，也可以不直接存数据库。

### 4.2 当前会话信息

用于右侧头部。

```ts
export interface RagConversationDetail {
  id: string
  title: string
  status: 'idle' | 'asking' | 'done'
  messages: RagMessage[]
}
```

字段说明：

1. `id`
   当前会话 id。
2. `title`
   当前会话标题。
3. `status`
   当前会话状态。
   - `idle`: 还没提问或等待输入
   - `asking`: 正在请求后端
   - `done`: 当前轮回答已完成
4. `messages`
   当前会话下的全部消息。

### 4.3 消息数据

用于右侧消息区渲染。

```ts
export interface RagMessage {
  id: string
  conversationId: string
  role: 'user' | 'assistant'
  content: string
  createdAt: string
  references?: string[]
}
```

字段说明：

1. `id`
   消息 id。
2. `conversationId`
   所属会话 id。
3. `role`
   消息角色。
4. `content`
   消息正文。
5. `createdAt`
   创建时间。
6. `references`
   仅 assistant 消息可选，表示这条回答引用了哪些知识来源。

### 4.4 输入区状态

```ts
export interface RagComposerState {
  inputValue: string
  isSubmitting: boolean
}
```

字段说明：

1. `inputValue`
   输入框内容。
2. `isSubmitting`
   是否正在发送问题，控制按钮 loading、禁止重复提交。

### 4.5 推荐问题

```ts
export interface RagQuickQuestion {
  id: string
  content: string
}
```

推荐问题不一定要存后端，第一版可以前端静态写死。

---

## 5. 后端需要存的数据

既然页面已经是多会话结构，后端建议至少有两张核心表。

### 5.1 会话表

建议表名：

`rag_conversations`

建议字段：

```py
id: str
user_id: int
title: str
conversation_summary: str
summary_updated_at: datetime | None
created_at: datetime
updated_at: datetime
```

字段说明：

1. `id`
   会话 id。可以用 uuid。
2. `user_id`
   所属用户 id，从 JWT 解出来，不让前端传。
3. `title`
   会话标题。
4. `conversation_summary`
   当前会话的历史摘要，用于上下文压缩。
5. `summary_updated_at`
   历史摘要最近一次更新时间。
6. `created_at`
   创建时间。
7. `updated_at`
   更新时间，新的消息进来时更新。

### 5.2 消息表

建议表名：

`rag_messages`

建议字段：

```py
id: str
conversation_id: str
role: str
content: str
references_json: str | None
created_at: datetime
```

字段说明：

1. `id`
   消息 id。
2. `conversation_id`
   所属会话 id。
3. `role`
   `user` 或 `assistant`。
4. `content`
   消息正文。
5. `references_json`
   assistant 消息的引用来源，第一版可以用 JSON 字符串存。
6. `created_at`
   创建时间。

### 5.3 第二版可选的长期记忆表

如果后面你想做“跨会话偏好记忆”，建议再单独加一张表：

`rag_user_memory`

建议字段：

```py
id: str
user_id: int
memory_key: str
memory_value: str
source: str
updated_at: datetime
```

这张表不是第一版必需，但适合保存这些长期偏好：

1. 用户更喜欢公共交通还是打车
2. 用户是否常带老人出行
3. 用户常见预算区间
4. 用户偏好的住宿类型

注意：

1. 这张表只存稳定偏好，不存整段聊天记录
2. 会话消息和长期偏好必须分开

### 5.4 为什么第一版仍以两张表为主

因为第一版还不需要：

1. 多成员会话
2. 消息编辑
3. 对话标签体系
4. 草稿
5. 向量检索日志

先把“一个用户有多条会话，一条会话有多条消息”这条主链路打通就够了。

---

## 6. 前端传给后端的数据

### 6.1 不要传的数据

下面这些不要让前端传：

1. `user_id`
2. `created_at`
3. `updated_at`
4. assistant 最终回答
5. 消息来源引用

这些都应该由后端自己生成或维护。

### 6.2 需要传的数据

按照当前页面，前端真正要传的核心字段只有这些：

1. `conversation_id`
2. `question`
3. `context`
4. JWT token

其中 `context` 很重要，因为它让 RAG 的回答更贴近主表单。

---

## 7. 推荐接口设计

第一版建议后端做 4 个接口。

### 7.1 新建对话

```http
POST /rag/conversation
```

请求体：

```json
{
  "title": "北京 3 天带父母"
}
```

返回体：

```json
{
  "success": true,
  "message": "创建会话成功",
  "data": {
    "id": "conv_001",
    "title": "北京 3 天带父母",
    "preview": "",
    "updatedAt": "2026-05-18 22:00:00"
  }
}
```

### 7.2 获取会话列表

```http
GET /rag/conversations
```

前端不需要传 `user_id`，只带 token。

返回体：

```json
{
  "success": true,
  "message": "获取会话列表成功",
  "data": [
    {
      "id": "conv_001",
      "title": "北京 3 天带父母",
      "preview": "住哪里更方便，节奏怎么安排",
      "updatedAt": "刚刚"
    },
    {
      "id": "conv_002",
      "title": "杭州周末轻松游",
      "preview": "西湖周边住宿和雨天方案",
      "updatedAt": "10 分钟前"
    }
  ]
}
```

### 7.3 获取某个会话详情

```http
GET /rag/conversation/{conversation_id}
```

返回体：

```json
{
  "success": true,
  "message": "获取会话详情成功",
  "data": {
    "id": "conv_001",
    "title": "北京 3 天带父母",
    "status": "done",
    "messages": [
      {
        "id": "msg_001",
        "conversationId": "conv_001",
        "role": "user",
        "content": "第一次去北京，3 天，带父母，预算中等，住哪里更方便？",
        "createdAt": "2026-05-18 22:01:00"
      },
      {
        "id": "msg_002",
        "conversationId": "conv_001",
        "role": "assistant",
        "content": "建议优先住交通方便、换乘少的区域。",
        "createdAt": "2026-05-18 22:01:03",
        "references": [
          "beijing.md#stay",
          "travel_rules_elderly.md"
        ]
      }
    ]
  }
}
```

### 7.4 发送问题

```http
POST /rag/ask
```

请求体：

```json
{
  "conversation_id": "conv_001",
  "question": "第一次去北京，3 天，带父母，预算中等，住哪里更方便？",
  "context": {
    "city": "北京",
    "trip_days": 3,
    "transportation": "public",
    "accommodation": "comfort",
    "preferences": ["历史文化"],
    "extra_info": "带父母，想轻松一点"
  }
}
```

返回体：

```json
{
  "success": true,
  "message": "回答成功",
  "data": {
    "userMessage": {
      "id": "msg_003",
      "conversationId": "conv_001",
      "role": "user",
      "content": "第一次去北京，3 天，带父母，预算中等，住哪里更方便？",
      "createdAt": "2026-05-18 22:05:00"
    },
    "assistantMessage": {
      "id": "msg_004",
      "conversationId": "conv_001",
      "role": "assistant",
      "content": "建议优先选择地铁方便、到核心景点通勤短的区域。",
      "createdAt": "2026-05-18 22:05:02",
      "references": [
        "beijing.md#transport",
        "travel_rules_elderly.md"
      ]
    }
  }
}
```

---

## 8. 前后端统一数据结构

这部分最关键，后面写代码时直接按这个落。

### 8.1 前端 TypeScript 类型

建议加到：

`frontend_ts/src/types/index.ts`

```ts
export interface RagConversationItem {
  id: string
  title: string
  preview: string
  updatedAt: string
  active?: boolean
}

export interface RagMessage {
  id: string
  conversationId: string
  role: 'user' | 'assistant'
  content: string
  createdAt: string
  references?: string[]
}

export interface RagConversationDetail {
  id: string
  title: string
  status: 'idle' | 'asking' | 'done'
  summary?: string
  messages: RagMessage[]
}

export interface RagAskContext {
  city?: string
  trip_days?: number
  transportation?: string
  accommodation?: string
  preferences?: string[]
  extra_info?: string
}

export interface RagCreateConversationRequest {
  title: string
}

export interface RagCreateConversationResponse {
  success: boolean
  message: string
  data: RagConversationItem | null
}

export interface RagConversationListResponse {
  success: boolean
  message: string
  data: RagConversationItem[]
}

export interface RagConversationDetailResponse {
  success: boolean
  message: string
  data: RagConversationDetail | null
}

export interface RagAskRequest {
  conversation_id: string
  question: string
  context?: RagAskContext
}

export interface RagAskResponse {
  success: boolean
  message: string
  data: {
    userMessage: RagMessage
    assistantMessage: RagMessage
  } | null
}
```

### 8.2 后端 Pydantic 模型

建议加到：

`backend_ts/app/schemas/datatype.py`

```py
from pydantic import BaseModel, Field
from typing import Optional


class RagConversationItem(BaseModel):
    id: str
    title: str
    preview: str = ""
    updatedAt: str


class RagMessage(BaseModel):
    id: str
    conversationId: str
    role: str
    content: str
    createdAt: str
    references: list[str] = Field(default_factory=list)


class RagConversationDetail(BaseModel):
    id: str
    title: str
    status: str
    summary: str = ""
    messages: list[RagMessage] = Field(default_factory=list)


class RagAskContext(BaseModel):
    city: str = ""
    trip_days: int = 0
    transportation: str = ""
    accommodation: str = ""
    preferences: list[str] = Field(default_factory=list)
    extra_info: str = ""


class RagCreateConversationRequest(BaseModel):
    title: str


class RagCreateConversationResponse(BaseModel):
    success: bool
    message: str
    data: Optional[RagConversationItem] = None


class RagConversationListResponse(BaseModel):
    success: bool
    message: str
    data: list[RagConversationItem] = Field(default_factory=list)


class RagConversationDetailResponse(BaseModel):
    success: bool
    message: str
    data: Optional[RagConversationDetail] = None


class RagAskRequest(BaseModel):
    conversation_id: str
    question: str
    context: Optional[RagAskContext] = None


class RagAskResult(BaseModel):
    userMessage: RagMessage
    assistantMessage: RagMessage


class RagAskResponse(BaseModel):
    success: bool
    message: str
    data: Optional[RagAskResult] = None
```

### 8.3 命名约定

这里建议统一：

1. 前端请求给后端时，主接口字段用 snake_case
2. 后端返回给前端时，可以继续保持当前文档里的 camelCase 风格

如果你想彻底统一，也可以全项目都用 snake_case，但前端展示层要自己做映射。

对你这个项目来说，最实用的是：

1. 请求体尽量贴后端：`conversation_id`
2. 返回体尽量贴前端组件：`conversationId`、`createdAt`

---

## 9. 页面和主规划表单怎么配合

RAG 问答页虽然是独立页面，但它最好吃到首页表单上下文。

也就是说，用户在首页已经填过这些信息时，前端后续可以带给 `/rag/ask`：

```json
{
  "city": "北京",
  "trip_days": 3,
  "transportation": "public",
  "accommodation": "comfort",
  "preferences": ["历史文化"],
  "extra_info": "带父母，想轻松一点"
}
```

这几个字段足够了，不要一开始就传太复杂。

这样做的好处：

1. RAG 回答更贴近主表单。
2. 后续用户再点“开始规划”时，建议和主流程上下文更一致。
3. 前端不用维护两套完全分离的数据语义。

---

## 10. 后端 LangGraph 怎么接

后端仍然建议用 LangGraph，但只负责“回答生成”这部分。

### 10.1 LangGraph 负责的链路

```text
收到 /rag/ask
-> 写入用户消息
-> parse_request
-> retrieve_documents
-> build_answer
-> 写入 assistant 消息
-> 返回两条消息
```

### 10.2 推荐状态

```py
from typing import TypedDict


class RagState(TypedDict):
    conversation_id: str
    question: str
    context: dict
    retrieved_docs: list[str]
    answer: str
    references: list[str]
```

### 10.3 节点职责

1. `parse_request`
   读取问题和 context。
2. `retrieve_documents`
   检索知识库相关内容。
3. `build_answer`
   生成回答和引用。

第一版不要做多 Agent，不要做复杂循环。

### 10.4 会话记忆怎么恢复

这份设计默认支持“会话级记忆”。

含义是：

1. 每个对话都有自己的 `conversation_id`
2. 切换对话时，前端重新请求该会话详情
3. 后端返回该会话的 `messages`
4. 当前会话历史就会被完整恢复

所以“切换对话后恢复记忆”不是额外魔法，而是基于：

`conversation_id -> messages -> 当前会话上下文`

这也是为什么当前页面必须先做“多会话模型”。

### 10.5 长期记忆怎么处理

除了会话级记忆，还可以有“用户级长期记忆”。

这部分不是第一版强制要求，但建议预留。

适合进入长期记忆的内容：

1. 用户偏爱公共交通
2. 用户通常是家庭出游
3. 用户常要求轻松行程
4. 用户预算通常是中等

不适合进入长期记忆的内容：

1. 某一轮具体问法
2. 某个临时城市问题
3. 单次对话里的即时安排

推荐原则：

1. 会话记忆解决“这一段聊天别忘”
2. 长期记忆解决“这个用户大概率长期偏好是什么”

### 10.6 为什么一定要做上下文压缩

如果一个会话持续变长，不能每次都把全部 `messages` 原样喂给模型。

原因：

1. token 成本会不断升高
2. 超过上下文窗口后，旧消息放不下
3. 很多旧消息没有必要逐字保留

所以正式实现时，建议做“摘要 + 最近消息”的双层上下文。

### 10.7 推荐的上下文拼装方式

模型最终拿到的上下文，不建议是“整个会话全量消息”，而建议是：

```text
系统提示
+ 当前用户问题
+ 当前表单 context
+ 会话历史摘要 summary
+ 最近几轮 messages
+ 检索到的 documents
```

这个结构已经足够支撑第一版。

### 10.8 推荐的压缩策略

建议做成最简单、最稳的版本：

1. 保留最近 6 到 10 条原始消息
2. 更早的消息压成一段 `summary`
3. 后续每次问答都带上 `summary + recent_messages`

触发时机建议二选一：

1. 当前会话消息条数超过 10 条
2. 或估算 token 超过阈值

压缩动作建议：

1. 取较早的一批消息
2. 调模型生成一段摘要
3. 回写到 `conversation_summary`
4. 后续推理只保留摘要和最近几轮消息

### 10.9 LangGraph 里怎么接上下文压缩

推荐把压缩能力作为问答链路前后的辅助步骤，而不是主图里的复杂分叉。

建议顺序：

```text
收到 /rag/ask
-> 读取会话 messages
-> 如有必要，先更新 conversation_summary
-> 取 summary + recent_messages
-> parse_request
-> retrieve_documents
-> build_answer
-> 写入 assistant 消息
-> 返回结果
```

也就是说，第一版 LangGraph 主图仍然保持 3 个节点不变：

1. `parse_request`
2. `retrieve_documents`
3. `build_answer`

上下文压缩放在图外层做就够了，这样实现简单，也更稳。

---

## 11. 知识库放什么

RAG 里建议只放稳定、可复用、偏经验型内容。

建议放：

1. 城市旅行经验
2. 住宿区域建议
3. 老人、亲子、预算、雨天等规则
4. 规划原则

建议文件：

1. `backend_ts/app/rag/knowledge/cities/beijing.md`
2. `backend_ts/app/rag/knowledge/cities/hangzhou.md`
3. `backend_ts/app/rag/knowledge/cities/chengdu.md`
4. `backend_ts/app/rag/knowledge/travel_rules_budget.md`
5. `backend_ts/app/rag/knowledge/travel_rules_family.md`
6. `backend_ts/app/rag/knowledge/travel_rules_elderly.md`
7. `backend_ts/app/rag/knowledge/planning_principles.md`

不要放：

1. 实时景点状态
2. 实时酒店价格
3. 实时票价
4. 实时路线耗时
5. 完整实时 POI 库

---

## 12. 推荐开发顺序

### 第一步

先把前后端类型和 schema 定义出来。

### 第二步

先做这 4 个接口空壳：

1. `POST /rag/conversation`
2. `GET /rag/conversations`
3. `GET /rag/conversation/{conversation_id}`
4. `POST /rag/ask`

### 第三步

前端把静态页改成真正的状态页：

1. 左侧切换不同会话
2. 右侧根据 `messages` 渲染聊天记录
3. 新建对话切空白会话

### 第四步

后端先不接 LangGraph，只返回假数据，把页面联调通。

### 第五步

再把 `/rag/ask` 接入 LangGraph 和知识库检索。

---

## 13. 最终结论

你现在这页已经不是单次问答页，而是一个“多会话 RAG 问答页”。

所以后面代码实现时，必须围绕这几个核心对象往下写：

1. `RagConversationItem`
2. `RagConversationDetail`
3. `RagMessage`
4. `RagAskContext`
5. `RagAskRequest / RagAskResponse`

后端核心只要守住这条主链：

`用户 -> 会话 -> 消息 -> RAG 回答 -> 返回消息`

只要数据结构先统一，后面无论是前端接状态、后端接数据库，还是 LangGraph 接知识库，都会顺很多。
