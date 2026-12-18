
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.clock import utcnow
from app.models.incident import ALLOWED_STATUS_TRANSITIONS, Incident, IncidentStatus, Priority
from app.models.priority_history import PriorityHistory
from app.models.user import User
from app.repositories.incident import IncidentRepository
from app.schemas.incident import IncidentCreate, IncidentUpdate


class IncidentServiceError(Exception):
    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message
        super().__init__(message)

class IncidentNotFoundError(IncidentServiceError):
    def __init__(self): super().__init__("INCIDENT_NOT_FOUND", "Инцидент не найден")

class InvalidStatusTransitionError(IncidentServiceError):
    def __init__(self, current: IncidentStatus, target: IncidentStatus):
        super().__init__("INVALID_STATUS_TRANSITION", f"Недопустимый переход статуса: {current.value} -> {target.value}")

class AccessDeniedError(IncidentServiceError):
    def __init__(self, message: str = "Доступ запрещен"): super().__init__("ACCESS_DENIED", message)

class IncidentService:
    def __init__(self, session: Session):
        self.session = session
        self.repository = IncidentRepository(session)

    def create_incident(self, data: IncidentCreate, reporter: User) -> Incident:
        incident = Incident(title=data.title, description=data.description,
                            priority=data.priority, status=IncidentStatus.NEW, reporter_id=reporter.id)
        try:
            self.repository.create(incident)
            self.session.commit()
            self.session.refresh(incident)
            return incident
        except IntegrityError as e:
            self.session.rollback()
            raise IncidentServiceError("VALIDATION_ERROR", str(e.orig))

    def get_incident(self, incident_id: int) -> Incident:
        incident = self.repository.get_by_id(incident_id)
        if not incident: raise IncidentNotFoundError()
        return incident

    def list_incidents(self, status=None, priority=None, sort_by="created_at",
                       sort_order="desc", limit=20, offset=0) -> tuple[list[Incident], int]:
        return self.repository.get_list(status=status, priority=priority,
                                        sort_by=sort_by, sort_order=sort_order, limit=limit, offset=offset)

    def update_incident(self, incident_id: int, data: IncidentUpdate, actor: User) -> Incident:
        incident = self.get_incident(incident_id)
        if data.status is not None or data.priority is not None:
            if actor.role.value != "ANALYST":
                raise AccessDeniedError("Только аналитик может изменять статус и приоритет")
        if data.status is not None and data.status != incident.status:
            self._validate_status_transition(incident.status, data.status)
            incident.status = data.status
        if data.priority is not None and data.priority != incident.priority:
            self._record_priority_change(incident, data.priority, actor.id)
        if data.title is not None: incident.title = data.title
        if data.description is not None: incident.description = data.description
        incident.updated_at = utcnow()
        try:
            self.repository.update(incident)
            self.session.commit()
            self.session.refresh(incident)
            return incident
        except IntegrityError as e:
            self.session.rollback()
            raise IncidentServiceError("VALIDATION_ERROR", str(e.orig))

    def delete_incident(self, incident_id: int, actor: User) -> None:
        if actor.role.value != "ANALYST":
            raise AccessDeniedError("Только аналитик может удалять инциденты")
        incident = self.get_incident(incident_id)
        try:
            self.repository.delete(incident)
            self.session.commit()
        except IntegrityError as e:
            self.session.rollback()
            raise IncidentServiceError("DELETE_ERROR", str(e.orig))

    def get_priority_history(self, incident_id: int) -> list[PriorityHistory]:
        self.get_incident(incident_id)
        return self.repository.get_priority_history(incident_id)

    def _validate_status_transition(self, current: IncidentStatus, target: IncidentStatus) -> None:
        allowed = ALLOWED_STATUS_TRANSITIONS.get(current, set())
        if target not in allowed: raise InvalidStatusTransitionError(current, target)

    def _record_priority_change(self, incident: Incident, new_priority: Priority, changed_by_id: int) -> None:
        history = PriorityHistory(incident_id=incident.id, old_priority=incident.priority,
                                  new_priority=new_priority, changed_by_id=changed_by_id)
        self.repository.add_priority_history(history)
        incident.priority = new_priority
