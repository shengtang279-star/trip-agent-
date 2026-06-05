from app.agent.trip_plan_builder import (
    build_trip_plan_response,
    parse_location,
    shorten_overall_suggestions,
)
from app.schemas.datatype import TripPlan


def _trip_request(**overrides) -> TripPlan:
    data = {
        "destination": "Guangzhou",
        "startDate": "2026-06-01",
        "endDate": "2026-06-02",
        "tripDays": 2,
        "transportation": "driving",
        "accommodation": "hotel",
        "preferences": ["museum"],
        "extraInfo": "",
    }
    data.update(overrides)
    return TripPlan(**data)


def test_build_trip_plan_response_preserves_frontend_contract_and_budget() -> None:
    result = build_trip_plan_response(
        request=_trip_request(),
        weather_raw=[
            {
                "date": "2026-06-01",
                "day_weather": "sunny",
                "night_weather": "cloudy",
                "day_temp": "28",
                "night_temp": "22",
                "wind_direction": "east",
                "wind_power": "3",
                "day_suggestion": "walk",
            }
        ],
        hotels_raw=[
            {
                "name": "Central Hotel",
                "address": "A road",
                "location": "113.1,23.1",
                "type": "hotel",
                "estimated_cost": "500 yuan",
                "photos": "hotel.jpg",
                "pros": "near subway",
                "cons": "small room",
            }
        ],
        attractions_raw=[
            {
                "day_index": 0,
                "name": "Museum",
                "address": "B road",
                "location": {"longitude": "113.2", "latitude": "23.2"},
                "ticket_price": "80 yuan",
                "visit_duration": "120 minutes",
                "description": "Indoor attraction",
            },
            {
                "day_index": 1,
                "name": "Park",
                "address": "C road",
                "location": "113.3,23.3",
                "ticket_price": 60,
                "visit_duration": 90,
                "description": "Outdoor attraction",
            },
        ],
        parsed_plan={"overall_suggestions": "First sentence。Second sentence。Third sentence。"},
    )

    assert result.city == "Guangzhou"
    assert len(result.days) == 2
    assert len(result.weather_info) == 2
    assert result.days[0].hotel.name == "Central Hotel"
    assert result.days[0].hotel.photos == ["hotel.jpg"]
    assert result.days[0].hotel.pros == ["near subway"]
    assert result.days[0].attractions[0].ticket_price == 80
    assert result.days[1].attractions[0].location.longitude == 113.3
    assert result.weather_info[1].date == "2026-06-02"
    assert result.overall_suggestions == "First sentence。Second sentence"
    assert result.budget.total_attractions == 140
    assert result.budget.total_hotels == 1000
    assert result.budget.total_meals == 320
    assert result.budget.total_transportation == 100
    assert result.budget.total == 1560


def test_parse_location_falls_back_to_zero_location() -> None:
    location = parse_location("invalid")

    assert location.longitude == 0.0
    assert location.latitude == 0.0


def test_shorten_overall_suggestions_limits_length() -> None:
    text = "A" * 200

    assert shorten_overall_suggestions(text, max_length=20) == "A" * 20
