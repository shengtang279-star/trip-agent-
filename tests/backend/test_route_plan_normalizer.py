from types import SimpleNamespace

from app.agent.route_plan_normalizer import parse_route_plan_result, normalize_route_plan_result, safe_int


def test_parse_route_plan_result_accepts_json_fenced_message() -> None:
    response = {
        "messages": [
            SimpleNamespace(
                content='```json\n{"day_index": 0, "nodes": [], "segments": []}\n```'
            )
        ]
    }

    assert parse_route_plan_result(response) == [
        {"day_index": 0, "nodes": [], "segments": []}
    ]


def test_safe_int_extracts_numbers_without_raising() -> None:
    assert safe_int("1,234 meters") == 1234
    assert safe_int(12.9) == 12
    assert safe_int(None) == 0
    assert safe_int("unknown") == 0


def test_normalize_route_plan_result_keeps_frontend_contract_fields() -> None:
    result = normalize_route_plan_result(
        [
            {
                "day_index": "day 2",
                "date": "2026-06-02",
                "route_summary": "Hotel to museum",
                "transportation_mode": "walking",
                "total_distance": "1,200m",
                "total_duration": "35 minutes",
                "nodes": [
                    {
                        "name": "Hotel",
                        "node_type": "hotel",
                        "address": "A road",
                        "location": {"longitude": "113.1", "latitude": "23.1"},
                        "ignored": "value",
                    },
                    {"name": "Museum"},
                ],
                "segments": [
                    {
                        "distance": "600m",
                        "duration": "15 minutes",
                        "polyline": None,
                    }
                ],
                "ignored": "value",
            }
        ]
    )

    assert result == [
        {
            "day_index": 2,
            "date": "2026-06-02",
            "route_summary": "Hotel to museum",
            "transportation_mode": "walking",
            "total_distance": 1200,
            "total_duration": 35,
            "nodes": [
                {
                    "name": "Hotel",
                    "node_type": "hotel",
                    "address": "A road",
                    "location": {"longitude": 113.1, "latitude": 23.1},
                },
                {
                    "name": "Museum",
                    "node_type": "",
                    "address": "",
                    "location": {"longitude": 0.0, "latitude": 0.0},
                },
            ],
            "segments": [
                {
                    "mode": "walking",
                    "distance": 600,
                    "duration": 15,
                    "polyline": "",
                }
            ],
        }
    ]
