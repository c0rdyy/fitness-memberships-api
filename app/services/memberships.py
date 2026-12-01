from datetime import date, timedelta

from sqlalchemy import or_, select, text
from sqlalchemy.orm import Session

from app.models import Client, Membership, Plan


class SaleTargetNotFoundError(Exception):
    pass


class ActiveMembershipExistsError(Exception):
    pass


def get_active_membership(
    db: Session, client_id: int, today: date
) -> Membership | None:
    statement = select(Membership).where(
        Membership.client_id == client_id,
        Membership.purchased_on <= today,
        Membership.expires_on >= today,
        or_(Membership.remaining_visits.is_(None), Membership.remaining_visits > 0),
    )
    return db.scalars(statement).one_or_none()


def sell_membership(db: Session, *, client_id: int, plan_id: int) -> Membership:
    with db.begin():
        db.execute(text("BEGIN IMMEDIATE"))
        today = date.today()

        if db.get(Client, client_id) is None:
            raise SaleTargetNotFoundError("Клиент не найден")

        plan = db.get(Plan, plan_id)
        if plan is None:
            raise SaleTargetNotFoundError("Тариф не найден")

        if get_active_membership(db, client_id, today) is not None:
            raise ActiveMembershipExistsError

        membership = Membership(
            client_id=client_id,
            plan_id=plan.id,
            purchased_on=today,
            expires_on=today + timedelta(days=plan.duration_days),
            remaining_visits=plan.visit_limit,
        )
        db.add(membership)

    return membership
