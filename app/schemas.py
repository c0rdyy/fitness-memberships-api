from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator

RUSSIAN_AREA_CODE_RANGES = (
    (200, 599),
    (810, 818),
    (820, 821),
    (831, 831),
    (833, 836),
    (840, 848),
    (850, 851),
    (855, 857),
    (860, 863),
    (865, 867),
    (869, 869),
    (871, 873),
    (877, 880),
    (900, 999),
)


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

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        area_code = int(value[2:5])
        if not any(
            start <= area_code <= end for start, end in RUSSIAN_AREA_CODE_RANGES
        ):
            raise ValueError("Введите номер с российским кодом")
        return value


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
