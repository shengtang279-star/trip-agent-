from pydantic import BaseModel, Field


class RoutePlanData(BaseModel):
    days: list[dict] = Field(default_factory=list)


class RoutePlanResponse(BaseModel):
    success: bool
    message: str
    data: RoutePlanData = Field(default_factory=RoutePlanData)
