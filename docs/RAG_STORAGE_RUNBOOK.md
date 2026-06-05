# RAG Storage Runbook

Updated: 2026-06-04

## Current Storage

The backend uses Chroma persistent storage for local RAG knowledge retrieval.
The storage path is configurable:

- `RAG_CHROMA_DIR`
- `RAG_COLLECTION_NAME`
- `RAG_TOP_K`

Local default:

- `RAG_CHROMA_DIR=app/rag/chroma_db`

Production recommendation:

- use an absolute mounted path, for example `/var/lib/trip-agent/chroma`
- persist that path as a server volume
- do not store mutable Chroma data inside the application source directory

## Deployment Notes

Knowledge Markdown files still live under `backend/app/rag/knowledge`.
The Chroma collection is synchronized lazily when retrieval is first used.

For a single-server deployment, a mounted local volume is acceptable. For
multi-instance deployment, move retrieval storage to an external vector store or
run a single writer/indexer process to avoid concurrent local index writes.

## Remaining Work

1. Add an explicit indexing command if startup-time lazy sync becomes too slow.
2. Decide the target vector backend before horizontal scaling.
3. Add operational backup/restore notes for the selected vector storage.
