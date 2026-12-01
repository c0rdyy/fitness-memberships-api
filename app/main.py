from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI
from sqlalchemy import select
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Plan
from app.routers.clients import router as clients_router
from app.schemas import PlanRead


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    plans = [
        {
            "id": 1,
            "name": "Разовое",
            "visit_limit": 1,
            "duration_days": 7,
            "price": 1000,
        },
        {
            "id": 2,
            "name": "8 занятий",
            "visit_limit": 8,
            "duration_days": 30,
            "price": 6000,
        },
        {
            "id": 3,
            "name": "Безлимит",
            "visit_limit": None,
            "duration_days": 30,
            "price": 9000,
        },
    ]

    with engine.begin() as connection:
        Base.metadata.create_all(connection)
        statement = insert(Plan).on_conflict_do_nothing(index_elements=["id"])
        connection.execute(statement, plans)

    yield


app = FastAPI(title="API фитнес-клуба", lifespan=lifespan)

app.include_router(clients_router)


@app.get(
    "/plans", response_model=list[PlanRead], summary="Список тарифов", tags=["Тарифы"]
)
def list_plans(db: Annotated[Session, Depends(get_db)]) -> list[Plan]:
    return list(db.scalars(select(Plan).order_by(Plan.id)))
