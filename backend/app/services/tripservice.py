from app.agent.llm_agent import LLMTravelAgent
from app.core.logging import get_logger
from app.schemas.datatype import TripPlan, TripPlanResponse


logger = get_logger(__name__)


class TripPlanningService:
    def _validate_trip_plan(self, trip_plan: TripPlan) -> TripPlanResponse | None:
        # Keep validation lightweight in this phase so request behavior stays
        # compatible while obvious bad input is rejected earlier.
        if not trip_plan.destination or not trip_plan.startDate or not trip_plan.endDate:
            return TripPlanResponse(success=False, message="Invalid trip plan data", data=None)

        if trip_plan.startDate > trip_plan.endDate:
            return TripPlanResponse(
                success=False,
                message="Start date cannot be after end date",
                data=None,
            )

        return None

    async def create_trip_plan(self, trip_plan: TripPlan) -> TripPlanResponse:
        validation_error = self._validate_trip_plan(trip_plan)
        if validation_error:
            logger.warning("trip plan validation failed for destination=%s", trip_plan.destination)
            return validation_error

        try:
            logger.info("generating trip plan for destination=%s", trip_plan.destination)
            agent = LLMTravelAgent(trip_plan)
            final_plan = await agent.run()
        except Exception:
            logger.exception("trip plan generation failed for destination=%s", trip_plan.destination)
            return TripPlanResponse(
                success=False,
                message="An error occurred while creating the trip plan",
                data=None,
            )

        if final_plan is None:
            logger.warning("trip plan generation returned empty result for destination=%s", trip_plan.destination)
            return TripPlanResponse(success=False, message="Failed to generate trip plan", data=None)

        logger.info("trip plan generated successfully for destination=%s", trip_plan.destination)
        return TripPlanResponse(success=True, message="Trip plan created", data=final_plan)


trip_service = TripPlanningService()
