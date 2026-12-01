from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import Session

from app.models import Client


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
