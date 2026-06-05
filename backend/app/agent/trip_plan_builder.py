import re
from datetime import datetime, timedelta

from app.core.logging import get_logger
from app.schemas.datatype import (
    Attraction,
    Budget,
    DayPlan,
    Hotel,
    Location,
    Meal,
    TripPlan,
    TripPlanRes,
    WeatherInfo,
)


logger = get_logger(__name__)


def shorten_overall_suggestions(text: str, max_sentences: int = 2, max_length: int = 120) -> str:
    """Compress long LLM suggestions for compact frontend display."""
    if not text:
        return ""

    cleaned = re.sub(r"\s+", " ", text).strip()
    sentences = [item.strip() for item in re.split(r"[。！？；??]\s*", cleaned) if item.strip()]
    short_text = "。".join(sentences[:max_sentences]).strip("。")
    if not short_text:
        short_text = cleaned

    return short_text[:max_length]


def parse_location(location_str: str) -> Location:
    """Parse AMap-style `longitude,latitude` strings into the shared model."""
    try:
        if not location_str or "," not in location_str:
            logger.warning("invalid location string format: %s", location_str)
        longitude_str, latitude_str = location_str.split(",")
        return Location(longitude=float(longitude_str), latitude=float(latitude_str))
    except Exception as exc:
        logger.warning("failed to parse location string value=%s error=%s", location_str, exc)
        return Location(longitude=0.0, latitude=0.0)


def _coerce_int(value, default: int) -> int:
    if isinstance(value, str):
        match = re.search(r"\d+", value)
        return int(match.group()) if match else default
    return int(value or default)


def _coerce_string_list(value) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        return value
    return []


def build_weather_info(request: TripPlan, weather_raw: list) -> list[WeatherInfo]:
    """Build frontend weather cards from normalized provider weather rows."""
    start_date = datetime.strptime(request.startDate, "%Y-%m-%d")
    weather_info: list[WeatherInfo] = []

    for day_index in range(request.tripDays):
        current_date = (start_date + timedelta(days=day_index)).strftime("%Y-%m-%d")
        current_weather = weather_raw[day_index] if day_index < len(weather_raw) else {}
        day_temp = int(current_weather.get("day_temp", current_weather.get("temp", 25)))
        weather_info.append(
            WeatherInfo(
                date=current_weather.get("date", current_date),
                day_weather=current_weather.get("day_weather", current_weather.get("dayweather", "查询失败")),
                night_weather=current_weather.get("night_weather", current_weather.get("nightweather", "查询失败")),
                day_temp=day_temp,
                night_temp=current_weather.get("night_temp", max(day_temp - 6, 0)),
                wind_direction=current_weather.get("wind_direction", current_weather.get("daywind", "查询失败")),
                wind_power=current_weather.get("wind_power", current_weather.get("daypower", "查询失败")),
                day_suggestion=current_weather.get("day_suggestion", current_weather.get("day_suggestion", "查询失败")),
            )
        )

    return weather_info


def build_hotel_info(request: TripPlan, hotels_raw: list[dict]) -> Hotel:
    """Normalize one hotel candidate into the frontend Hotel contract."""
    if not hotels_raw:
        return Hotel(
            name="未获取到酒店信息",
            address=f"{request.destination}市区",
            location=Location(longitude=0.0, latitude=0.0),
            type=request.accommodation,
            price_range="待确认",
            rating="待确认",
            distance="待确认",
            estimated_cost=400,
        )

    hotel: dict = hotels_raw[0]
    location_data = hotel.get("location") or {}
    if isinstance(location_data, dict):
        hotel_location = Location(
            longitude=float(location_data.get("longitude", 0.0)),
            latitude=float(location_data.get("latitude", 0.0)),
        )
    elif isinstance(location_data, str):
        hotel_location = parse_location(location_data)
    else:
        hotel_location = Location(longitude=0.0, latitude=0.0)

    photos = _coerce_string_list(hotel.get("photos", hotel.get("photo", [])))
    image_url = hotel.get("image_url") or (photos[0] if photos else None)

    return Hotel(
        name=hotel.get("name", "酒店信息有误"),
        address=hotel.get("address", "酒店地址信息有误"),
        location=hotel_location,
        type=hotel.get("type", request.accommodation),
        price_range=str(hotel.get("price_range", "待确认")),
        rating=str(hotel.get("rating", "待确认")),
        distance=str(hotel.get("distance", "待确认")),
        estimated_cost=_coerce_int(hotel.get("estimated_cost", 400), 400),
        photos=photos,
        image_url=image_url,
        traffic_time_to_core=str(hotel.get("traffic_time_to_core", "")),
        traffic_mode=str(hotel.get("traffic_mode", "")),
        recommendation_reason=str(hotel.get("recommendation_reason", "")),
        pros=_coerce_string_list(hotel.get("pros", [])),
        cons=_coerce_string_list(hotel.get("cons", [])),
    )


def build_attractions_info(request: TripPlan, attractions_raw: list[dict]) -> list[Attraction]:
    """Normalize attraction provider rows into reusable day-plan templates."""
    attractions: list[Attraction] = []

    for item in attractions_raw:
        location_data = item.get("location") or {}
        if isinstance(location_data, dict):
            location = Location(
                longitude=float(location_data.get("longitude", 0.0)),
                latitude=float(location_data.get("latitude", 0.0)),
            )
        elif isinstance(location_data, str):
            location = parse_location(location_data)
        else:
            location = Location(longitude=0.0, latitude=0.0)

        rating_raw = item.get("rating", 0)
        rating = 0.0 if isinstance(rating_raw, list) else float(rating_raw or 0)

        attractions.append(
            Attraction(
                day_index=int(item.get("day_index", 0)),
                area=item.get("area", ""),
                cluster_reason=item.get("cluster_reason", ""),
                name=item.get("name", "景点信息有误"),
                address=item.get("address", "地址信息有误"),
                location=location,
                visit_duration=_coerce_int(item.get("visit_duration", 120), 120),
                description=item.get("description", "推荐景点(默认描述)"),
                category=item.get("category", "景点"),
                ticket_price=_coerce_int(item.get("ticket_price", 60), 60),
                rating=rating,
                photos=item.get("photos", []),
                poi_id=item.get("poi_id", ""),
                image_url=item.get("image_url"),
            )
        )

    return attractions


def build_days(request: TripPlan, hotel: Hotel, attraction_templates: list[Attraction]) -> list[DayPlan]:
    """Assemble each DayPlan while preserving the existing simple grouping strategy."""
    start_date = datetime.strptime(request.startDate, "%Y-%m-%d")
    days: list[DayPlan] = []

    for day_index in range(request.tripDays):
        current_date = (start_date + timedelta(days=day_index)).strftime("%Y-%m-%d")
        daily_attractions: list[Attraction] = [
            item for item in attraction_templates
            if item.day_index == day_index
        ]

        if not daily_attractions:
            start = day_index * 4
            daily_attractions = attraction_templates[start:start + 4]

        meals = [
            Meal(type="breakfast", name="酒店早餐", description="建议在酒店内用早餐", estimated_cost=30),
            Meal(type="lunch", name="当地特色午餐", description="体验当地风味", estimated_cost=50),
            Meal(type="dinner", name="轻松晚餐", description="结束一天行程后就近用餐", estimated_cost=80),
        ]

        days.append(
            DayPlan(
                date=current_date,
                day_index=day_index,
                description=f"第 {day_index + 1} 天建议围绕 {request.destination} 经典区域安排游玩。",
                transportation=request.transportation,
                accommodation=request.accommodation,
                hotel=hotel.model_copy(deep=True),
                attractions=daily_attractions,
                meals=meals,
            )
        )

    return days


def build_trip_plan_response(
    request: TripPlan,
    weather_raw: list,
    hotels_raw: list[dict],
    attractions_raw: list[dict],
    parsed_plan: dict,
) -> TripPlanRes:
    """Build the final TripPlanRes without touching LLM, MCP, or network state."""
    hotel = build_hotel_info(request, hotels_raw)
    hotel_candidates = [build_hotel_info(request, [item]) for item in hotels_raw]
    attractions = build_attractions_info(request, attractions_raw)
    weather_info = build_weather_info(request, weather_raw)
    days = build_days(request, hotel, attractions)

    # Budget calculation stays deterministic so API contract tests can cover it.
    total_attractions = sum(
        attraction.ticket_price
        for day in days
        for attraction in day.attractions
    )
    total_hotels = sum(day.hotel.estimated_cost for day in days if day.hotel)
    total_meals = sum(meal.estimated_cost for day in days for meal in day.meals)
    total_transportation = request.tripDays * 50

    return TripPlanRes(
        city=request.destination,
        start_date=request.startDate,
        end_date=request.endDate,
        days=days,
        weather_info=weather_info,
        hotel_candidates=hotel_candidates,
        overall_suggestions=shorten_overall_suggestions(
            parsed_plan.get(
                "overall_suggestions",
                f"这是为您生成的 {request.destination} {request.tripDays} 天旅行建议，请结合天气和现场情况灵活调整。",
            )
        ),
        budget=Budget(
            total_attractions=total_attractions,
            total_hotels=total_hotels,
            total_meals=total_meals,
            total_transportation=total_transportation,
            total=total_attractions + total_hotels + total_meals + total_transportation,
        ),
    )
