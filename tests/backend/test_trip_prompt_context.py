from types import SimpleNamespace

from app.agent.trip_prompt_context import build_draft_itinerary_payload, extract_message_content
from app.schemas.datatype import TripPlan


def _trip_request(**overrides) -> TripPlan:
    data = {
        "destination": "Guangzhou",
        "startDate": "2026-06-01",
        "endDate": "2026-06-03",
        "tripDays": 3,
        "transportation": "metro",
        "accommodation": "hotel",
        "preferences": ["museum", "food"],
        "extraInfo": "slow pace",
    }
    data.update(overrides)
    return TripPlan(**data)


def test_build_draft_itinerary_payload_uses_request_and_workflow_state() -> None:
    state = {
        "weather_raw": [{"date": "2026-06-01"}],
        "attractions_raw": [{"name": "Museum"}],
        "hotels_raw": [{"name": "Hotel"}],
    }

    payload = build_draft_itinerary_payload(_trip_request(), state)

    assert payload["destination"] == "Guangzhou"
    assert payload["tripDays"] == 3
    assert payload["preferences"] == "museum、food"
    assert payload["extraInfo"] == "slow pace"
    assert payload["weather_raw"] == [{"date": "2026-06-01"}]
    assert payload["attractions_raw"] == [{"name": "Museum"}]
    assert payload["hotels_raw"] == [{"name": "Hotel"}]


def test_build_draft_itinerary_payload_preserves_legacy_defaults() -> None:
    payload = build_draft_itinerary_payload(
        _trip_request(preferences=[], extraInfo=""),
        {},
    )

    assert payload["preferences"] == "无特殊偏好"
    assert payload["extraInfo"] == "无"
    assert payload["weather_raw"] == {}
    assert payload["attractions_raw"] == []
    assert payload["hotels_raw"] == []


def test_extract_message_content_accepts_message_like_and_plain_values() -> None:
    assert extract_message_content(SimpleNamespace(content="draft")) == "draft"
    assert extract_message_content({"text": "draft"}) == "{'text': 'draft'}"
