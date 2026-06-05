import pytest

from app.agent.trip_plan_builder import build_trip_plan_response
from app.schemas.datatype import TripPlan
from app.services import tripservice as trip_module
from app.services.tripservice import TripPlanningService


def _trip_request(**overrides) -> TripPlan:
    data = {
        "destination": "Guangzhou",
        "startDate": "2026-06-01",
        "endDate": "2026-06-02",
        "tripDays": 2,
        "transportation": "metro",
        "accommodation": "hotel",
        "preferences": ["museum"],
        "extraInfo": "",
    }
    data.update(overrides)
    return TripPlan(**data)


@pytest.mark.anyio
async def test_trip_service_rejects_invalid_date_range() -> None:
    response = await TripPlanningService().create_trip_plan(
        _trip_request(startDate="2026-06-03", endDate="2026-06-02")
    )

    assert response.success is False
    assert response.data is None


@pytest.mark.anyio
async def test_trip_service_returns_failure_when_agent_raises(monkeypatch) -> None:
    class FakeAgent:
        def __init__(self, trip_plan):
            self.trip_plan = trip_plan

        async def run(self):
            raise RuntimeError("provider unavailable")

    monkeypatch.setattr(trip_module, "LLMTravelAgent", FakeAgent)

    response = await TripPlanningService().create_trip_plan(_trip_request())

    assert response.success is False
    assert response.data is None


@pytest.mark.anyio
async def test_trip_service_returns_failure_when_agent_returns_empty(monkeypatch) -> None:
    class FakeAgent:
        def __init__(self, trip_plan):
            self.trip_plan = trip_plan

        async def run(self):
            return None

    monkeypatch.setattr(trip_module, "LLMTravelAgent", FakeAgent)

    response = await TripPlanningService().create_trip_plan(_trip_request())

    assert response.success is False
    assert response.data is None


@pytest.mark.anyio
async def test_trip_service_returns_success_when_agent_returns_plan(monkeypatch) -> None:
    trip_plan = _trip_request()
    expected_plan = build_trip_plan_response(
        request=trip_plan,
        weather_raw=[],
        hotels_raw=[],
        attractions_raw=[],
        parsed_plan={},
    )

    class FakeAgent:
        def __init__(self, trip_plan):
            self.trip_plan = trip_plan

        async def run(self):
            return expected_plan

    monkeypatch.setattr(trip_module, "LLMTravelAgent", FakeAgent)

    response = await TripPlanningService().create_trip_plan(trip_plan)

    assert response.success is True
    assert response.data == expected_plan
