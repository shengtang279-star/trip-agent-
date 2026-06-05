from typing import Any

from app.schemas.datatype import TripPlan


def build_draft_itinerary_payload(request: TripPlan, state: dict[str, Any]) -> dict[str, Any]:
    """
    Build the LLM prompt payload from workflow state without invoking the LLM.

    Keeping this pure makes prompt-contract changes testable before touching
    the LangGraph orchestration node.
    """
    return {
        "destination": request.destination,
        "startDate": request.startDate,
        "endDate": request.endDate,
        "tripDays": request.tripDays,
        "transportation": request.transportation,
        "accommodation": request.accommodation,
        "preferences": "、".join(request.preferences) if request.preferences else "无特殊偏好",
        "extraInfo": request.extraInfo or "无",
        "weather_raw": state.get("weather_raw", {}),
        "attractions_raw": state.get("attractions_raw", []),
        "hotels_raw": state.get("hotels_raw", []),
    }


def extract_message_content(result: Any) -> str:
    """Normalize LangChain message-like objects and plain values to text."""
    return result.content if hasattr(result, "content") else str(result)
