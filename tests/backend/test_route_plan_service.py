import pytest

from app.schemas.datatype import RoutePlan
from app.services import route_plan_service as route_module
from app.services.route_plan_service import RoutePlanningService


def _route_payload(**overrides) -> RoutePlan:
    data = {
        "city": "Guangzhou",
        "start_date": "2026-06-01",
        "end_date": "2026-06-02",
        "attractions": [[{"name": "Museum"}]],
        "hotel": {"name": "Hotel"},
    }
    data.update(overrides)
    return RoutePlan(**data)


@pytest.mark.anyio
async def test_route_validation_rejects_missing_city() -> None:
    response = await RoutePlanningService().plan_route(_route_payload(city=""))

    assert response.success is False
    assert response.data.days == []


@pytest.mark.anyio
async def test_route_plan_success_uses_normalized_days(monkeypatch) -> None:
    async def fake_fetch_route_plan_result(**kwargs):
        return [
            {
                "day_index": 0,
                "date": "2026-06-01",
                "nodes": [{"name": "Hotel"}, {"name": "Museum"}],
                "segments": [],
                "total_distance": 0,
                "total_duration": 0,
            }
        ]

    async def fake_fill_real_route_segments(route_days):
        route_days[0]["segments"] = [
            {"mode": "driving", "distance": 1000, "duration": 600, "polyline": "1,1;2,2"}
        ]
        route_days[0]["total_distance"] = 1000
        route_days[0]["total_duration"] = 600
        return route_days

    monkeypatch.setattr(route_module, "fetch_route_plan_result", fake_fetch_route_plan_result)
    monkeypatch.setattr(route_module, "fill_real_route_segments", fake_fill_real_route_segments)

    response = await RoutePlanningService().plan_route(_route_payload())

    assert response.success is True
    assert response.data.days[0]["total_distance"] == 1000
    assert response.data.days[0]["segments"][0]["polyline"] == "1,1;2,2"


@pytest.mark.anyio
async def test_route_plan_failure_returns_empty_days(monkeypatch) -> None:
    async def fake_fetch_route_plan_result(**kwargs):
        raise RuntimeError("provider unavailable")

    monkeypatch.setattr(route_module, "fetch_route_plan_result", fake_fetch_route_plan_result)

    response = await RoutePlanningService().plan_route(_route_payload())

    assert response.success is False
    assert response.data.days == []
