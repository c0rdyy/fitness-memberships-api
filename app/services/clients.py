from datetime import date

from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import Session

from app.models import Client
from app.schemas import ClientDetailRead, MembershipRead
from app.services.memberships import get_active_membership


class PhoneAlreadyExistsError(Exception):
    pass


def register_client(db: Session, *, name: str, phone: str) -> int:
    statement = (
        insert(Client)
        .values(name=name, phone=phone)
        .on_conflict_do_nothing(index_elements=[Client.phone])
        .returning(Client.id)
    )

    with db.begin():
        client_id = db.scalar(statement)
        if client_id is None:
            raise PhoneAlreadyExistsError

    return client_id


def get_client_details(db: Session, client_id: int) -> ClientDetailRead | None:
    client = db.get(Client, client_id)
    if client is None:
        return None

    membership = get_active_membership(db, client.id, date.today())

    return ClientDetailRead(
        id=client.id,
        name=client.name,
        phone=client.phone,
        active_membership=(
            MembershipRead.model_validate(membership) if membership else None
        ),
    )
