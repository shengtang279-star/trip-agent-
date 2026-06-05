from __future__ import annotations

from datetime import datetime
import json
import time
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.llm import get_llm
from app.core.logging import get_logger
from app.orm.model import RagConversation, RagMessage, User
from app.rag.graph.rag_graph import RagGraphRunner
from app.repositories.rag_repository import rag_conversation_repository
from app.schemas.datatype import (
    RagAskRequest,
    RagConversationDetail,
    RagConversationItem,
    RagMessageItem,
)


MAX_RECENT_MESSAGES = 8
SUMMARY_TRIGGER_COUNT = 10
logger = get_logger(__name__)


def _now() -> datetime:
    # 统一时间源，便于会话排序和消息排序。
    return datetime.now()


def _format_datetime(value: datetime | None) -> str:
    if not value:
        return ""
    return value.strftime("%Y-%m-%d %H:%M:%S")


def _build_preview(text: str) -> str:
    # 会话列表只展示短摘要，避免标题区太长。
    compact = " ".join(text.split()).strip()
    return compact[:48]


def _parse_references(raw: str | None) -> list[str]:
    # references_json 以字符串入库，这里统一转回列表。
    if not raw:
        return []

    try:
        data = json.loads(raw)
        return data if isinstance(data, list) else []
    except json.JSONDecodeError:
        return []


def _serialize_message(message: RagMessage) -> RagMessageItem:
    # 数据库对象转接口对象，避免路由层重复组装字段。
    return RagMessageItem(
        id=message.id,
        conversationId=message.conversation_id,
        role=message.role,
        content=message.content,
        createdAt=_format_datetime(message.create_time),
        references=_parse_references(message.references_json),
    )


def _serialize_conversation(conversation: RagConversation) -> RagConversationItem:
    # 会话列表只需要最后一条消息的预览。
    preview = ""
    # 这里不能直接无条件访问 relationship。
    # 如果 messages 没有预加载，异步 ORM 会触发懒加载，从而在非 greenlet 上下文里报 MissingGreenlet。
    loaded_messages = conversation.__dict__.get("messages")
    if loaded_messages:
        preview = _build_preview(loaded_messages[-1].content)

    return RagConversationItem(
        id=conversation.id,
        title=conversation.title,
        preview=preview,
        updatedAt=_format_datetime(conversation.update_time),
    )


async def _load_conversation(
    db: AsyncSession,
    conversation_id: str,
    user_id: int,
) -> RagConversation | None:
    return await rag_conversation_repository.get_with_messages(
        db=db,
        conversation_id=conversation_id,
        user_id=user_id,
    )


def _coerce_context(context: object) -> dict:
    # 前端可能传 dict，也可能传 Pydantic 对象，这里统一转成 dict。
    if context is None:
        return {}
    if hasattr(context, "model_dump"):
        return context.model_dump(exclude_none=True)
    if isinstance(context, dict):
        return context
    return {}


def _extract_recent_messages(messages: list[RagMessage]) -> list[dict]:
    # 只保留最近几轮消息，供后续上下文拼装使用。
    recent_messages = messages[-MAX_RECENT_MESSAGES:]
    return [{"role": item.role, "content": item.content} for item in recent_messages]


def _refresh_summary_if_needed(conversation: RagConversation) -> bool:
    # 消息过长时，把较早内容压缩成摘要，减少后续上下文长度。
    if len(conversation.messages) <= SUMMARY_TRIGGER_COUNT:
        return False

    older_messages = conversation.messages[:-MAX_RECENT_MESSAGES]
    if not older_messages:
        return False

    summary_parts: list[str] = []
    for item in older_messages[-6:]:
        role_name = "用户" if item.role == "user" else "助手"
        summary_parts.append(f"{role_name}:{_build_preview(item.content)}")

    new_summary = " | ".join(summary_parts).strip()
    if not new_summary or new_summary == conversation.conversation_summary:
        return False

    conversation.conversation_summary = new_summary[:600]
    conversation.summary_updated_at = _now()
    return True


def _extract_chunk_text(chunk: object) -> str:
    # 兼容不同 chunk 结构，只抽取真正可显示的文本内容。
    content = getattr(chunk, "content", "")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        texts: list[str] = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                texts.append(item.get("text", ""))
        return "".join(texts)
    return str(content or "")


def _sse(payload: dict) -> str:
    # FastAPI StreamingResponse 使用的 SSE 格式。
    return f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"


class RagService:
    def __init__(self) -> None:
        self.graph_runner = RagGraphRunner()

 
    async def create_conversation(
        self,
        db: AsyncSession,
        user: User,
        title: str,
    ) -> RagConversationItem:
        # 新会话先落库，消息为空；真正提问时再往这条会话里追加消息。
        timestamp = _now()
        conversation = RagConversation(
            id=uuid4().hex,
            user_id=user.id,
            title=title.strip() or "新建对话",
            conversation_summary="",
            summary_updated_at=None,
            create_time=timestamp,
            update_time=timestamp,
        )
        conversation = await rag_conversation_repository.create(db, conversation)
        # 新建会话时不要主动访问或赋值 relationship。
        # 在异步 SQLAlchemy 里，这里会触发 messages 的懒加载，
        # 从而抛出 MissingGreenlet。
        return _serialize_conversation(conversation)

    async def list_conversations(self, db: AsyncSession, user: User) -> list[RagConversationItem]:
        # 最近更新的会话排前面，符合聊天产品常见展示习惯。
        conversations = await rag_conversation_repository.list_for_user(db, user.id)
        return [_serialize_conversation(item) for item in conversations]

    async def get_conversation_detail(
        self,
        db: AsyncSession,
        user: User,
        conversation_id: str,
    ) -> RagConversationDetail | None:
        # 切换会话时，用完整消息恢复这条会话的上下文。
        conversation = await _load_conversation(db, conversation_id, user.id)
        if not conversation:
            return None

        # 会话状态由消息数量决定，0 条消息是 idle，1 条以上是 done。
        status = "done" if conversation.messages else "idle"
        return RagConversationDetail(
            id=conversation.id,
            title=conversation.title,
            status=status,
            summary=conversation.conversation_summary or "",
            messages=[_serialize_message(item) for item in conversation.messages],
        )

    async def delete_conversation(
        self,
        db: AsyncSession,
        user: User,
        conversation_id: str,
    ) -> bool:
        # 仅允许删除当前登录用户自己的会话，消息依赖 ORM 级联一并删除。
        conversation = await _load_conversation(db, conversation_id, user.id)
        if not conversation:
            return False

        await rag_conversation_repository.delete(db, conversation)
        return True

    async def stream_answer(
        self,
        db: AsyncSession,
        user: User,
        payload: RagAskRequest,
    ):
        # 这是 RAG 的主链路：
        # 保存用户消息 -> 组装上下文 -> 生成 prompt -> 流式回答 -> 保存 assistant 消息。
        conversation = await _load_conversation(db, payload.conversation_id, user.id)
        if not conversation:
            yield _sse({"type": "error", "message": "会话不存在或无权限访问"})
            return

        question = payload.question.strip()
        if not question:
            yield _sse({"type": "error", "message": "问题不能为空"})
            return

        now = _now()
        # 空会话的第一条问题，会顺手成为这条会话的标题。
        if conversation.title == "新建对话" and not conversation.messages:
            conversation.title = question[:24]

        user_message = RagMessage(
            id=uuid4().hex,
            conversation_id=conversation.id,
            role="user",
            content=question,
            references_json=None,
            create_time=now,
            update_time=now,
        )
        conversation.messages.append(user_message)
        conversation.update_time = now
        await rag_conversation_repository.add_message(db, user_message)

        # 提交后重新加载会话，确保最新消息已经进入关系字段，后面取 recent messages 更稳。
        conversation = await _load_conversation(db, conversation.id, user.id)
        if not conversation:
            yield _sse({"type": "error", "message": "会话加载失败"})
            return

        if _refresh_summary_if_needed(conversation):
            await rag_conversation_repository.commit(db)

        recent_messages = _extract_recent_messages(conversation.messages)
        # LangGraph 负责把问题、上下文、摘要和检索结果组装成最终 prompt。
        graph_state = await self.graph_runner.run(
            {
                "conversation_id": conversation.id,
                "question": question,
                "context": _coerce_context(payload.context),
                "summary": conversation.conversation_summary or "",
                "recent_messages": recent_messages,
            }
        )

        assistant_message_id = uuid4().hex
        # 先通知前端 assistant 消息开始生成，前端可以先挂一个空消息气泡。
        yield _sse(
            {
                "type": "start",
                "userMessage": _serialize_message(user_message).model_dump(),
                "assistantMessage": {
                    "id": assistant_message_id,
                    "conversationId": conversation.id,
                    "role": "assistant",
                    "content": "",
                    "createdAt": _format_datetime(_now()),
                    "references": graph_state.get("references", []),
                },
            }
        )

        llm = get_llm()
        answer_parts: list[str] = []
        started_at = time.perf_counter()
        try:
            # ???????????????????????? SSE ?????
            async for chunk in llm.astream(graph_state.get("prompt", "")):
                text = _extract_chunk_text(chunk)
                if not text:
                    continue
                answer_parts.append(text)
                yield _sse({"type": "delta", "content": text})
        except Exception as error:
            elapsed_ms = int((time.perf_counter() - started_at) * 1000)
            logger.exception("rag llm stream failed conversation_id=%s elapsed_ms=%s", conversation.id, elapsed_ms)
            await rag_conversation_repository.rollback(db)
            yield _sse({"type": "error", "message": f"流式回答失败: {error}"})
            return

        answer = "".join(answer_parts).strip()
        elapsed_ms = int((time.perf_counter() - started_at) * 1000)
        logger.info(
            "rag llm stream completed conversation_id=%s chars=%s elapsed_ms=%s",
            conversation.id,
            len(answer),
            elapsed_ms,
        )
        assistant_time = _now()
        # 完整回答入库，保证刷新页面后还能恢复完整历史。
        assistant_message = RagMessage(
            id=assistant_message_id,
            conversation_id=conversation.id,
            role="assistant",
            content=answer or "暂无建议，请换一种问法再试。",
            references_json=json.dumps(graph_state.get("references", []), ensure_ascii=False),
            create_time=assistant_time,
            update_time=assistant_time,
        )
        conversation.update_time = assistant_time
        await rag_conversation_repository.add_message(db, assistant_message)

        refreshed_conversation = await _load_conversation(db, conversation.id, user.id)
        if not refreshed_conversation:
            yield _sse({"type": "error", "message": "会话保存失败"})
            return

        final_assistant = next(
            item for item in refreshed_conversation.messages if item.id == assistant_message_id
        )
        yield _sse(
            {
                "type": "done",
                "assistantMessage": _serialize_message(final_assistant).model_dump(),
                "conversation": _serialize_conversation(refreshed_conversation).model_dump(),
            }
        )


rag_service = RagService()
