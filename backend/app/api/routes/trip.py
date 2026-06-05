from fastapi import APIRouter, Depends

from app.orm.model import User
from app.schemas.datatype import TripPlan, TripPlanResponse
from app.services.auth import get_current_user
from app.services.tripservice import trip_service


tripRouter = APIRouter()


@tripRouter.post("/trip", response_model=TripPlanResponse)
async def create_trip(
    trip_plan: TripPlan,
    current_user: User = Depends(get_current_user),
) -> TripPlanResponse:
    # Keep the authenticated user dependency at the route layer so service
    # logic stays focused on trip generation only.
    _ = current_user
    return await trip_service.create_trip_plan(trip_plan)
