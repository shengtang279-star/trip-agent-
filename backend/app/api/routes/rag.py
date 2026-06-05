from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.orm.database import get_db
from app.orm.model import User
from app.schemas.datatype import (
    RagAskRequest,
    RagConversationDetailResponse,
    RagConversationListResponse,
    RagCreateConversationRequest,
    RagCreateConversationResponse,
    RagDeleteConversationResponse,
)
from app.services.auth import get_current_user
from app.services.rag_service import rag_service


rag_router = APIRouter(prefix="/rag", tags=["rag"])


@rag_router.post("/conversation", response_model=RagCreateConversationResponse)
async def create_conversation(
    payload: RagCreateConversationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RagCreateConversationResponse:
    item = await rag_service.create_conversation(db, current_user, payload.title)
    return RagCreateConversationResponse(
        success=True,
        message="创建会话成功",
        data=item,
    )


@rag_router.get("/conversations", response_model=RagConversationListResponse)
async def list_conversations(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RagConversationListResponse:
    items = await rag_service.list_conversations(db, current_user)
    return RagConversationListResponse(
        success=True,
        message="获取会话列表成功",
        data=items,
    )


@rag_router.get("/conversation/{conversation_id}", response_model=RagConversationDetailResponse)
async def get_conversation_detail(
    conversation_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RagConversationDetailResponse:
    detail = await rag_service.get_conversation_detail(db, current_user, conversation_id)
    if not detail:
        return RagConversationDetailResponse(
            success=False,
            message="会话不存在",
            data=None,
        )

    return RagConversationDetailResponse(
        success=True,
        message="获取会话详情成功",
        data=detail,
    )


@rag_router.delete("/conversation/{conversation_id}", response_model=RagDeleteConversationResponse)
async def delete_conversation(
    conversation_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> RagDeleteConversationResponse:
    deleted = await rag_service.delete_conversation(db, current_user, conversation_id)
    if not deleted:
        return RagDeleteConversationResponse(
            success=False,
            message="会话不存在或无法删除",
        )

    return RagDeleteConversationResponse(
        success=True,
        message="删除会话成功",
    )


@rag_router.post("/ask")
async def ask_rag_stream(
    payload: RagAskRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    generator = rag_service.stream_answer(db, current_user, payload)
    return StreamingResponse(generator, media_type="text/event-stream")
