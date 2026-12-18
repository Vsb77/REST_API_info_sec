from typing import Optional

from sqlalchemy import asc, case, desc, func, select
from sqlalchemy.orm import Session

from app.models.incident import Incident, IncidentStatus, Priority
from app.models.priority_history import PriorityHistory


class IncidentRepository:
    def __init__(self, session: Session):
        self.session = session

    def create(self, incident: Incident) -> Incident:
        self.session.add(incident)
        self.session.flush()
        return incident

    def get_by_id(self, incident_id: int) -> Optional[Incident]:
        return self.session.get(Incident, incident_id)

    def get_list(self, status: Optional[IncidentStatus] = None, priority: Optional[Priority] = None,
                 sort_by: str = "created_at", sort_order: str = "desc", limit: int = 20, offset: int = 0) -> tuple[list[Incident], int]:
        query = select(Incident)
        if status: query = query.where(Incident.status == status)
        if priority: query = query.where(Incident.priority == priority)
        count_query = select(func.count()).select_from(query.subquery())
        total = self.session.execute(count_query).scalar()
        # Enum хранится строкой, поэтому ORDER BY по нему шёл бы по алфавиту.
        # Сортируем по логическому порядку: LOW < MEDIUM < HIGH < CRITICAL, NEW < ... < CLOSED.
        priority_rank = case({p: i for i, p in enumerate(Priority)}, value=Incident.priority)
        status_rank = case({s: i for i, s in enumerate(IncidentStatus)}, value=Incident.status)
        allowed = {"created_at": Incident.created_at, "updated_at": Incident.updated_at,
                   "priority": priority_rank, "status": status_rank, "title": Incident.title}
        sort_column = allowed.get(sort_by, Incident.created_at)
        order_func = desc if sort_order == "desc" else asc
        query = query.order_by(order_func(sort_column), order_func(Incident.id)).limit(min(limit, 100)).offset(offset)
        incidents = self.session.execute(query).scalars().all()
        return list(incidents), total

    def update(self, incident: Incident) -> Incident:
        self.session.flush()
        return incident

    def delete(self, incident: Incident) -> None:
        self.session.delete(incident)
        self.session.flush()

    def get_priority_history(self, incident_id: int) -> list[PriorityHistory]:
        query = select(PriorityHistory).where(PriorityHistory.incident_id == incident_id).order_by(PriorityHistory.changed_at)
        return list(self.session.execute(query).scalars().all())

    def add_priority_history(self, history: PriorityHistory) -> PriorityHistory:
        self.session.add(history)
        self.session.flush()
        return history
