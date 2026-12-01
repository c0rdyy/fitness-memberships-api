from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import (
    ClientCreate,
    ClientDetailRead,
    ClientRead,
    MembershipCreate,
    MembershipRead,
    PhoneNumber,
    VisitCreated,
    VisitRead,
)
from app.services.clients import (
    PhoneAlreadyExistsError,
    find_client_by_phone,
    get_client_details,
    register_client,
)
from app.services.memberships import (
    ActiveMembershipExistsError,
    SaleTargetNotFoundError,
    sell_membership,
)
from app.services.visits import (
    NoActiveMembershipError,
    get_visit_history,
    record_visit,
)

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


@router.post(
    "/{client_id}/memberships",
    response_model=MembershipRead,
    status_code=status.HTTP_201_CREATED,
    summary="Продажа абонемента",
)
def create_membership(
    client_id: int, data: MembershipCreate, db: Annotated[Session, Depends(get_db)]
) -> MembershipRead:
    try:
        membership = sell_membership(db, client_id=client_id, plan_id=data.plan_id)
    except SaleTargetNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Клиент или тариф не найден",
        ) from exc
    except ActiveMembershipExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="У клиента уже есть активный абонемент",
        ) from exc

    return MembershipRead.model_validate(membership)


@router.get("/{client_id}", response_model=ClientDetailRead, summary="Карточка клиента")
def read_client(
    client_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> ClientDetailRead:
    details = get_client_details(db, client_id)
    if details is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Клиент не найден"
        )
    return details


@router.post(
    "/{client_id}/visits",
    response_model=VisitCreated,
    status_code=status.HTTP_201_CREATED,
    summary="Отметить посещение",
)
def create_visit(
    client_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> VisitCreated:
    try:
        return record_visit(db, client_id)
    except NoActiveMembershipError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нет активного абонемента",
        ) from exc


@router.get(
    "/{client_id}/visits",
    response_model=list[VisitRead],
    summary="История посещений",
)
def read_visits(
    client_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> list[VisitRead]:
    visits = get_visit_history(db, client_id)
    return [VisitRead.model_validate(visit) for visit in visits]


@router.get("", response_model=ClientRead, summary="Поиск клиента по телефону")
def search_client(
    phone: PhoneNumber,
    db: Annotated[Session, Depends(get_db)],
) -> ClientRead:
    client = find_client_by_phone(db, phone)
    if client is None:
        raise HTTPException(status_code=404, detail="Клиент не найден")

    return ClientRead.model_validate(client)
