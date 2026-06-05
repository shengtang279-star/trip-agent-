from pathlib import Path

from app.core.settings import get_settings


def test_rag_chroma_relative_path_resolves_under_backend_root(monkeypatch) -> None:
    get_settings.cache_clear()
    monkeypatch.setenv("RAG_CHROMA_DIR", "storage/chroma")
    monkeypatch.setenv("RAG_TOP_K", "6")

    settings = get_settings()

    assert settings.rag_chroma_path == settings.backend_root / "storage/chroma"
    assert settings.rag_top_k == 6
    get_settings.cache_clear()


def test_rag_chroma_absolute_path_is_preserved(monkeypatch) -> None:
    get_settings.cache_clear()
    absolute_path = str(Path("C:/trip-agent/chroma"))
    monkeypatch.setenv("RAG_CHROMA_DIR", absolute_path)

    settings = get_settings()

    assert settings.rag_chroma_path == Path(absolute_path)
    get_settings.cache_clear()
