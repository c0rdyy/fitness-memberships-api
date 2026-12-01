from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class PlanRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    visit_limit: int | None
    duration_days: int
    price: int


class ClientCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    phone: str = Field(pattern=r"^\+7[0-9]{10}$", examples=["+79991234567"])


class ClientRead(BaseModel):
    id: int
    name: str
    phone: str


class MembershipCreate(BaseModel):
    plan_id: int


class MembershipRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    client_id: int
    plan_id: int
    purchased_on: date
    expires_on: date
    remaining_visits: int | None


class ClientDetailRead(ClientRead):
    active_membership: MembershipRead | None


class VisitCreated(BaseModel):
    id: int
    remaining_visits: int | None


class VisitRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    membership_id: int
    visited_at: datetime
