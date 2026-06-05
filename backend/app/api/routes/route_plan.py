from fastapi import APIRouter, Depends

from app.orm.model import User
from app.schemas.datatype import RoutePlan
from app.schemas.route_plan import RoutePlanResponse
from app.services.auth import get_current_user
from app.services.route_plan_service import route_service


route_planRouter = APIRouter()


@route_planRouter.post("/route", response_model=RoutePlanResponse)
async def route(
    data: RoutePlan,
    current_user: User = Depends(get_current_user),
) -> RoutePlanResponse:
    _ = current_user
    return await route_service.plan_route(data)
