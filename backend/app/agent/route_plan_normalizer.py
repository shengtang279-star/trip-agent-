import json
import re
from typing import Any


def parse_route_plan_result(result: Any) -> list[dict]:
    """Parse the route agent response while accepting messages and JSON fences."""
    if isinstance(result, dict):
        result = result["messages"][-1].content

    match = re.search(r"```(?:json)?\s*(.*?)\s*```", str(result), re.DOTALL)
    if match:
        result = match.group(1)

    data = json.loads(str(result).strip())
    return data if isinstance(data, list) else [data]


def safe_int(value: Any) -> int:
    """Convert provider/model numeric strings to int without raising."""
    if isinstance(value, (int, float)):
        return int(value)

    if isinstance(value, str):
        match = re.search(r"\d+", value.replace(",", ""))
        if match:
            return int(match.group())

    return 0


def normalize_route_plan_result(route_days: list[dict]) -> list[dict]:
    """
    Keep only the stable fields needed by the frontend map renderer.

    This function is intentionally pure: no LLM, MCP, network, or settings
    access, so route response compatibility can be tested cheaply.
    """
    normalized_days: list[dict] = []

    for day in route_days:
        nodes = []
        for node in day.get("nodes", []):
            location = node.get("location") or {}
            nodes.append(
                {
                    "name": node.get("name", ""),
                    "node_type": node.get("node_type", ""),
                    "address": node.get("address", ""),
                    "location": {
                        "longitude": float(location.get("longitude", 0) or 0),
                        "latitude": float(location.get("latitude", 0) or 0),
                    },
                }
            )

        segments = []
        for segment in day.get("segments", []):
            segments.append(
                {
                    "mode": segment.get("mode", day.get("transportation_mode", "driving")),
                    "distance": safe_int(segment.get("distance")),
                    "duration": safe_int(segment.get("duration")),
                    "polyline": segment.get("polyline", "") or "",
                }
            )

        normalized_days.append(
            {
                "day_index": safe_int(day.get("day_index")),
                "date": day.get("date", ""),
                "route_summary": day.get("route_summary", ""),
                "transportation_mode": day.get("transportation_mode", "driving"),
                "total_distance": safe_int(day.get("total_distance")),
                "total_duration": safe_int(day.get("total_duration")),
                "nodes": nodes,
                "segments": segments,
            }
        )

    return normalized_days
