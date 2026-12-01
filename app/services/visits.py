from datetime import date

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.models import Membership, Visit
from app.schemas import VisitCreated
from app.services.memberships import get_active_membership


class NoActiveMembershipError(Exception):
    pass


def record_visit(db: Session, client_id: int) -> VisitCreated:
    with db.begin():
        db.execute(text("BEGIN IMMEDIATE"))
        membership = get_active_membership(db, client_id, date.today())
        if membership is None:
            raise NoActiveMembershipError

        if membership.remaining_visits is not None:
            membership.remaining_visits -= 1

        visit = Visit(membership_id=membership.id)
        db.add(visit)
        db.flush()

        return VisitCreated(id=visit.id, remaining_visits=membership.remaining_visits)


def get_visit_history(db: Session, client_id: int) -> list[Visit]:
    statement = (
        select(Visit)
        .join(Membership, Visit.membership_id == Membership.id)
        .where(Membership.client_id == client_id)
        .order_by(Visit.visited_at.desc(), Visit.id.desc())
    )

    return list(db.scalars(statement))
