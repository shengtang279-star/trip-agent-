from __future__ import annotations

import hashlib
from pathlib import Path
import re
from typing import Any

import chromadb
from chromadb import Documents, EmbeddingFunction, Embeddings
from chromadb.config import Settings
from openai import OpenAI

from app.core.settings import get_settings


BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_DIR = BASE_DIR / "knowledge"

app_settings = get_settings()
CHROMA_DIR = app_settings.rag_chroma_path
COLLECTION_NAME = app_settings.rag_collection_name


def _slugify(text: str) -> str:
    lowered = text.strip().lower()
    lowered = re.sub(r"[^a-z0-9\u4e00-\u9fff]+", "-", lowered)
    return lowered.strip("-") or "section"


def _content_hash(*parts: str) -> str:
    payload = "\n".join(parts).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _iter_chunks() -> list[dict[str, str]]:
    chunks: list[dict[str, str]] = []

    if not KNOWLEDGE_DIR.exists():
        return chunks

    for file_path in KNOWLEDGE_DIR.rglob("*.md"):
        content = file_path.read_text(encoding="utf-8")
        sections = re.split(r"^##\s+", content, flags=re.MULTILINE)

        title = ""
        if sections:
            first_line = sections[0].splitlines()[0].strip() if sections[0].splitlines() else ""
            title = first_line.lstrip("#").strip()

        for section in sections[1:]:
            lines = section.splitlines()
            if not lines:
                continue

            heading = lines[0].strip()
            body = "\n".join(line.strip() for line in lines[1:] if line.strip())
            if not body:
                continue

            relative = file_path.relative_to(KNOWLEDGE_DIR).as_posix()
            ref = f"{relative}#{_slugify(heading)}"
            chunks.append(
                {
                    "id": ref,
                    "title": title,
                    "heading": heading,
                    "ref": ref,
                    "content": body,
                    "path": relative,
                    "content_hash": _content_hash(title, heading, body),
                }
            )

    return chunks


def _build_query_text(question: str, context: dict | None = None) -> str:
    context = context or {}
    pieces: list[str] = [question.strip()]

    city = str(context.get("city", "")).strip()
    if city:
        pieces.append(f"destination: {city}")

    preferences = context.get("preferences", [])
    if preferences:
        pieces.append(f"preferences: {' '.join(str(item) for item in preferences)}")

    extra_info = str(context.get("extra_info", "")).strip()
    if extra_info:
        pieces.append(f"extra requirements: {extra_info}")

    return "\n".join(piece for piece in pieces if piece)


class OpenAICompatibleEmbeddingFunction(EmbeddingFunction[Documents]):
    def __init__(self) -> None:
        self.client = OpenAI(
            api_key=app_settings.require_llm_api_key(),
            base_url=app_settings.llm_base_url_or_none,
        )

    def __call__(self, input: Documents) -> Embeddings:
        response = self.client.embeddings.create(
            model=app_settings.embedding_model,
            input=list(input),
        )
        return [item.embedding for item in response.data]


_collection = None


def _get_collection():
    global _collection
    if _collection is None:
        # Embedding setup can require external credentials, so keep it out of
        # module import and initialize only when RAG retrieval is actually used.
        embedding_function = OpenAICompatibleEmbeddingFunction()
        client = chromadb.PersistentClient(
            path=str(CHROMA_DIR),
            settings=Settings(anonymized_telemetry=False),
        )
        _collection = client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=embedding_function,
        )
    return _collection


def _sync_collection() -> None:
    collection = _get_collection()
    chunks = _iter_chunks()
    existing = collection.get(include=["metadatas"])
    existing_ids = set(existing.get("ids", []))
    current_ids = {chunk["id"] for chunk in chunks}

    stale_ids = list(existing_ids - current_ids)
    if stale_ids:
        collection.delete(ids=stale_ids)

    if not chunks:
        return

    existing_metadata = {
        item_id: metadata or {}
        for item_id, metadata in zip(existing.get("ids", []), existing.get("metadatas", []))
        if item_id in current_ids
    }
    changed_chunks = [
        chunk
        for chunk in chunks
        if existing_metadata.get(chunk["id"], {}).get("content_hash") != chunk["content_hash"]
    ]
    if not changed_chunks:
        return

    changed_ids = [chunk["id"] for chunk in changed_chunks]
    existing_changed_ids = [chunk_id for chunk_id in changed_ids if chunk_id in existing_ids]
    if existing_changed_ids:
        collection.delete(ids=existing_changed_ids)

    collection.add(
        ids=changed_ids,
        documents=[f"{chunk['title']}\n{chunk['heading']}\n{chunk['content']}" for chunk in changed_chunks],
        metadatas=[
            {
                "title": chunk["title"],
                "heading": chunk["heading"],
                "ref": chunk["ref"],
                "path": chunk["path"],
                "content_hash": chunk["content_hash"],
            }
            for chunk in changed_chunks
        ],
    )


def _format_result(document: str, metadata: dict[str, Any]) -> dict[str, str]:
    lines = document.splitlines()
    content = "\n".join(lines[2:]).strip() if len(lines) > 2 else document

    return {
        "title": str(metadata.get("title", "")),
        "heading": str(metadata.get("heading", "")),
        "ref": str(metadata.get("ref", "")),
        "content": content,
        "path": str(metadata.get("path", "")),
    }


def retrieve_documents(question: str, context: dict | None = None, top_k: int | None = None) -> list[dict[str, str]]:
    _sync_collection()
    collection = _get_collection()

    query_text = _build_query_text(question, context)
    if not query_text:
        query_text = "travel accommodation budget itinerary"

    result = collection.query(
        query_texts=[query_text],
        n_results=top_k or app_settings.rag_top_k,
        include=["documents", "metadatas"],
    )

    documents = result.get("documents", [[]])[0]
    metadatas = result.get("metadatas", [[]])[0]

    return [
        _format_result(document, metadata or {})
        for document, metadata in zip(documents, metadatas)
    ]
