from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional
from app.models.user_subscription import SubscriptionStatus
from app.models.subscription_plan import PlanType


class UserSubscriptionBase(BaseModel):
    user_id: int
    product_id: int
    plan_id: int
    end_date: datetime


class UserSubscriptionCreate(UserSubscriptionBase):
    pass


class UserSubscriptionUpdate(BaseModel):
    end_date: Optional[datetime] = None
    status: Optional[SubscriptionStatus] = None


class UserSubscriptionResponse(BaseModel):
    id: int
    user_id: int
    product_id: int
    plan_id: int
    start_date: str
    end_date: str
    status: SubscriptionStatus

    model_config = {"from_attributes": True}
