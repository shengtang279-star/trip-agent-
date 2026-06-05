from datetime import datetime
from types import SimpleNamespace

import pytest

from app.services import rag_service as rag_module
from app.services.rag_service import RagService


class FakeRagRepository:
    def __init__(self, conversations=None) -> None:
        self.conversations = conversations or []
        self.created = None
        self.deleted = None
        self.loaded = None

    async def create(self, db, conversation):
        self.created = conversation
        return conversation

    async def list_for_user(self, db, user_id):
        return self.conversations

    async def get_with_messages(self, db, conversation_id, user_id):
        self.loaded = (conversation_id, user_id)
        return self.conversations[0] if self.conversations else None

    async def delete(self, db, conversation):
        self.deleted = conversation

    async def add_message(self, db, message):
        self.created = message

    async def commit(self, db):
        return None

    async def rollback(self, db):
        return None


@pytest.mark.anyio
async def test_rag_service_create_conversation_uses_repository(monkeypatch) -> None:
    fake_repo = FakeRagRepository()
    monkeypatch.setattr(rag_module, "rag_conversation_repository", fake_repo)

    item = await RagService().create_conversation(
        db=object(),
        user=SimpleNamespace(id=7),
        title="  Planning  ",
    )

    assert fake_repo.created.user_id == 7
    assert fake_repo.created.title == "Planning"
    assert item.title == "Planning"


@pytest.mark.anyio
async def test_rag_service_list_conversations_uses_repository(monkeypatch) -> None:
    conversation = SimpleNamespace(
        id="conv-1",
        title="Trip",
        update_time=datetime(2026, 6, 4, 12, 0, 0),
        messages=[SimpleNamespace(content="latest answer")],
    )
    fake_repo = FakeRagRepository([conversation])
    monkeypatch.setattr(rag_module, "rag_conversation_repository", fake_repo)

    items = await RagService().list_conversations(
        db=object(),
        user=SimpleNamespace(id=7),
    )

    assert len(items) == 1
    assert items[0].id == "conv-1"
    assert items[0].preview == "latest answer"


@pytest.mark.anyio
async def test_rag_service_delete_conversation_uses_repository(monkeypatch) -> None:
    conversation = SimpleNamespace(id="conv-1")
    fake_repo = FakeRagRepository([conversation])
    monkeypatch.setattr(rag_module, "rag_conversation_repository", fake_repo)

    deleted = await RagService().delete_conversation(
        db=object(),
        user=SimpleNamespace(id=7),
        conversation_id="conv-1",
    )

    assert deleted is True
    assert fake_repo.loaded == ("conv-1", 7)
    assert fake_repo.deleted is conversation
