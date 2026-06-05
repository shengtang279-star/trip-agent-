from typing import Any

import asyncio
import time
import httpx

from app.core.logging import get_logger
from app.core.settings import get_settings


settings = get_settings()
logger = get_logger(__name__)

AMAP_WEB_SERVICE_KEY = settings.amap_maps_api_key or settings.amap_api_key or ""
AMAP_DRIVING_URL = "https://restapi.amap.com/v3/direction/driving"
AMAP_WALKING_URL = "https://restapi.amap.com/v3/direction/walking"


def _empty_segment(mode: str) -> dict[str, Any]:
    return {"mode": mode, "distance": 0, "duration": 0, "polyline": ""}


def _build_coordinate_text(node: dict[str, Any]) -> str:
    location = node.get("location") or {}
    longitude = location.get("longitude", 0)
    latitude = location.get("latitude", 0)
    return f"{longitude},{latitude}"


def _merge_step_polylines(steps: list[dict[str, Any]]) -> str:
    polylines = [step.get("polyline", "") for step in steps if step.get("polyline")]
    return ";".join(polylines)


async def _fetch_amap_json(url: str, params: dict[str, Any]) -> dict[str, Any]:
    # AMap failures should degrade one route segment, not crash the whole route
    # planning response. Retry count and timeout are centralized in settings.
    attempts = settings.amap_max_retries + 1
    for attempt_index in range(attempts):
        try:
            async with httpx.AsyncClient(timeout=settings.amap_timeout_seconds) as client:
                response = await client.get(url, params=params)
                response.raise_for_status()
                return response.json()
        except httpx.HTTPError:
            if attempt_index >= attempts - 1:
                logger.warning("amap route http request failed attempts=%s url=%s", attempts, url)
                return {}
            await asyncio.sleep(settings.amap_retry_delay_seconds)

    return {}


async def fetch_real_route_segment(
    origin: str,
    destination: str,
    mode: str,
) -> dict[str, Any]:
    started_at = time.perf_counter()
    if not AMAP_WEB_SERVICE_KEY:
        return _empty_segment(mode)

    normalized_mode = mode if mode in {"driving", "walking"} else "driving"

    if normalized_mode == "walking":
        url = AMAP_WALKING_URL
        params = {
            "key": AMAP_WEB_SERVICE_KEY,
            "origin": origin,
            "destination": destination,
        }
    else:
        url = AMAP_DRIVING_URL
        params = {
            "key": AMAP_WEB_SERVICE_KEY,
            "origin": origin,
            "destination": destination,
            "extensions": "all",
        }

    data = await _fetch_amap_json(url, params)

    if data.get("status") != "1":
        elapsed_ms = int((time.perf_counter() - started_at) * 1000)
        logger.warning(
            "amap route segment unavailable mode=%s origin=%s destination=%s elapsed_ms=%s",
            normalized_mode,
            origin,
            destination,
            elapsed_ms,
        )
        return _empty_segment(normalized_mode)

    route = data.get("route") or {}
    paths = route.get("paths") or []
    if not paths:
        elapsed_ms = int((time.perf_counter() - started_at) * 1000)
        logger.warning(
            "amap route segment empty mode=%s origin=%s destination=%s elapsed_ms=%s",
            normalized_mode,
            origin,
            destination,
            elapsed_ms,
        )
        return _empty_segment(normalized_mode)

    path = paths[0]
    steps = path.get("steps") or []

    segment = {
        "mode": normalized_mode,
        "distance": int(path.get("distance", 0) or 0),
        "duration": int(path.get("duration", 0) or 0),
        "polyline": _merge_step_polylines(steps),
    }
    elapsed_ms = int((time.perf_counter() - started_at) * 1000)
    logger.info(
        "amap route segment completed mode=%s distance=%s duration=%s elapsed_ms=%s",
        normalized_mode,
        segment["distance"],
        segment["duration"],
        elapsed_ms,
    )
    return segment


async def fill_real_route_segments(route_days: list[dict[str, Any]]) -> list[dict[str, Any]]:
    for day in route_days:
        nodes = day.get("nodes") or []
        if len(nodes) < 2:
            day["segments"] = []
            day["total_distance"] = 0
            day["total_duration"] = 0
            continue

        mode = day.get("transportation_mode", "driving")
        real_segments: list[dict[str, Any]] = []
        total_distance = 0
        total_duration = 0

        for index in range(len(nodes) - 1):
            origin = _build_coordinate_text(nodes[index])
            destination = _build_coordinate_text(nodes[index + 1])

            segment = await fetch_real_route_segment(
                origin=origin,
                destination=destination,
                mode=mode,
            )
            real_segments.append(segment)
            total_distance += segment["distance"]
            total_duration += segment["duration"]

        day["segments"] = real_segments
        day["total_distance"] = total_distance
        day["total_duration"] = total_duration

    return route_days
