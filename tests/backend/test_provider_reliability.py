from types import SimpleNamespace

import pytest

from app.agent import llm as llm_module
from app.integrations import amap_route_client


def test_get_llm_passes_timeout_and_retry_settings(monkeypatch) -> None:
    captured = {}

    class FakeChatOpenAI:
        def __init__(self, **kwargs):
            captured.update(kwargs)

    monkeypatch.setattr(llm_module, "ChatOpenAI", FakeChatOpenAI)
    monkeypatch.setattr(
        llm_module,
        "settings",
        SimpleNamespace(
            require_llm_api_key=lambda: "test-key",
            llm_model_name="test-model",
            llm_base_url_or_none=None,
            llm_timeout_seconds=12,
            llm_max_retries=3,
        ),
    )

    model = llm_module.get_llm()

    assert isinstance(model, FakeChatOpenAI)
    assert captured["timeout"] == 12
    assert captured["max_retries"] == 3


@pytest.mark.anyio
async def test_amap_route_segment_returns_empty_when_key_missing(monkeypatch) -> None:
    monkeypatch.setattr(amap_route_client, "AMAP_WEB_SERVICE_KEY", "")

    segment = await amap_route_client.fetch_real_route_segment(
        origin="113.1,23.1",
        destination="113.2,23.2",
        mode="walking",
    )

    assert segment == {"mode": "walking", "distance": 0, "duration": 0, "polyline": ""}


@pytest.mark.anyio
async def test_amap_route_segment_degrades_on_provider_failure(monkeypatch) -> None:
    async def fake_fetch_amap_json(url, params):
        return {}

    monkeypatch.setattr(amap_route_client, "AMAP_WEB_SERVICE_KEY", "test-key")
    monkeypatch.setattr(amap_route_client, "_fetch_amap_json", fake_fetch_amap_json)

    segment = await amap_route_client.fetch_real_route_segment(
        origin="113.1,23.1",
        destination="113.2,23.2",
        mode="driving",
    )

    assert segment == {"mode": "driving", "distance": 0, "duration": 0, "polyline": ""}


@pytest.mark.anyio
async def test_amap_route_segment_parses_successful_response(monkeypatch) -> None:
    async def fake_fetch_amap_json(url, params):
        return {
            "status": "1",
            "route": {
                "paths": [
                    {
                        "distance": "1200",
                        "duration": "600",
                        "steps": [{"polyline": "1,1;2,2"}, {"polyline": "2,2;3,3"}],
                    }
                ]
            },
        }

    monkeypatch.setattr(amap_route_client, "AMAP_WEB_SERVICE_KEY", "test-key")
    monkeypatch.setattr(amap_route_client, "_fetch_amap_json", fake_fetch_amap_json)

    segment = await amap_route_client.fetch_real_route_segment(
        origin="113.1,23.1",
        destination="113.2,23.2",
        mode="walking",
    )

    assert segment == {
        "mode": "walking",
        "distance": 1200,
        "duration": 600,
        "polyline": "1,1;2,2;2,2;3,3",
    }
