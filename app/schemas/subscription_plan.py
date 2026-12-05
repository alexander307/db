from pydantic import BaseModel, Field
from app.models.subscription_plan import PlanType


class SubscriptionPlanBase(BaseModel):
    plan_type: PlanType
    duration_days: int = Field(..., gt=0)
    price: int = Field(..., ge=0)


class SubscriptionPlanCreate(SubscriptionPlanBase):
    pass


class SubscriptionPlanUpdate(BaseModel):
    plan_type: Optional[PlanType] = None
    duration_days: Optional[int] = Field(None, gt=0)
    price: Optional[int] = Field(None, ge=0)


class SubscriptionPlanResponse(SubscriptionPlanBase):
    id: int

    model_config = {"from_attributes": True}
