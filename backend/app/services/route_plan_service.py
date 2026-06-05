from typing import Any

from app.agent.agent_route_plan import fetch_route_plan_result
from app.core.logging import get_logger
from app.integrations.amap_route_client import fill_real_route_segments
from app.schemas.datatype import RoutePlan
from app.schemas.route_plan import RoutePlanData, RoutePlanResponse


logger = get_logger(__name__)


def _build_route_response(success: bool, message: str, days: list[dict[str, Any]] | None = None) -> RoutePlanResponse:
    return RoutePlanResponse(
        success=success,
        message=message,
        data=RoutePlanData(days=days or []),
    )


class RoutePlanningService:
    def _validate_request(self, data: RoutePlan) -> RoutePlanResponse | None:
        if not data.city:
            return _build_route_response(False, "城市不能为空")

        if not data.attractions:
            return _build_route_response(False, "景点数据不能为空")

        if not data.hotel:
            return _build_route_response(False, "酒店数据不能为空")

        return None

    async def plan_route(self, data: RoutePlan) -> RoutePlanResponse:
        validation_error = self._validate_request(data)
        if validation_error:
            logger.warning("route plan validation failed for city=%s", data.city)
            return validation_error

        try:
            logger.info("planning route for city=%s", data.city)
            route_days = await fetch_route_plan_result(
                city=data.city,
                start_date=data.start_date,
                end_date=data.end_date,
                attractions=data.attractions,
                hotel=data.hotel,
                transportation_preference="driving",
            )

            # Preserve the legacy route behavior while making the external API
            # key lookup consistent with the centralized settings layer.
            route_days = await fill_real_route_segments(route_days)
        except Exception:
            logger.exception("route planning failed for city=%s", data.city)
            return _build_route_response(False, "路线规划发生错误")

        logger.info("route planning completed for city=%s", data.city)
        return _build_route_response(True, "路线规划成功", route_days)


route_service = RoutePlanningService()
