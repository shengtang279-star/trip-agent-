from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.orm.model import RagConversation, RagMessage


class RagConversationRepository:
    async def get_with_messages(
        self,
        db: AsyncSession,
        conversation_id: str,
        user_id: int,
    ) -> RagConversation | None:
        # Always eager-load messages in async SQLAlchemy to avoid accidental
        # lazy-loading outside the greenlet context.
        result = await db.execute(
            select(RagConversation)
            .where(
                RagConversation.id == conversation_id,
                RagConversation.user_id == user_id,
            )
            .options(selectinload(RagConversation.messages))
            .execution_options(populate_existing=True)
        )
        return result.scalar_one_or_none()

    async def list_for_user(self, db: AsyncSession, user_id: int) -> list[RagConversation]:
        result = await db.execute(
            select(RagConversation)
            .where(RagConversation.user_id == user_id)
            .options(selectinload(RagConversation.messages))
            .order_by(RagConversation.update_time.desc())
        )
        return list(result.scalars().all())

    async def create(self, db: AsyncSession, conversation: RagConversation) -> RagConversation:
        db.add(conversation)
        await db.commit()
        await db.refresh(conversation)
        return conversation

    async def delete(self, db: AsyncSession, conversation: RagConversation) -> None:
        await db.delete(conversation)
        await db.commit()

    async def add_message(self, db: AsyncSession, message: RagMessage) -> None:
        db.add(message)
        await db.commit()

    async def commit(self, db: AsyncSession) -> None:
        await db.commit()

    async def rollback(self, db: AsyncSession) -> None:
        await db.rollback()


rag_conversation_repository = RagConversationRepository()
