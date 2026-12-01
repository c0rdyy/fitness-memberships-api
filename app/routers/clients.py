from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ClientCreate, ClientRead
from app.services.clients import PhoneAlreadyExistsError, register_client

router = APIRouter(prefix="/clients", tags=["Клиенты"])


@router.post(
    "",
    response_model=ClientRead,
    status_code=status.HTTP_201_CREATED,
    summary="Создание клиента",
)
def create_client(
    data: ClientCreate, db: Annotated[Session, Depends(get_db)]
) -> ClientRead:
    try:
        client_id = register_client(db, name=data.name, phone=data.phone)
    except PhoneAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Клиент с таким номером телефона уже существует",
        ) from exc

    return ClientRead(id=client_id, name=data.name, phone=data.phone)
