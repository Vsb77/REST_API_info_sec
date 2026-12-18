import logging
from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_role
from app.db.session import get_db
from app.models.user import Role, User
from app.schemas.incident import (
    IncidentCreate,
    IncidentListParams,
    IncidentListResponse,
    IncidentResponse,
    IncidentUpdate,
    PriorityHistoryResponse,
)
from app.services.incident import IncidentService

logger = logging.getLogger("incident_api.incidents")
router = APIRouter(prefix="/incidents", tags=["incidents"])

def get_service(db: Annotated[Session, Depends(get_db)]) -> IncidentService:
    return IncidentService(db)

@router.post("", response_model=IncidentResponse, status_code=status.HTTP_201_CREATED)
def create_incident(body: IncidentCreate, response: Response,
                    actor: Annotated[User, Depends(get_current_user)],
                    service: Annotated[IncidentService, Depends(get_service)]) -> IncidentResponse:
    incident = service.create_incident(body, actor)
    response.headers["Location"] = f"/incidents/{incident.id}"
    logger.info("incident.created id=%s reporter_id=%s", incident.id, actor.id)
    return IncidentResponse.model_validate(incident)

@router.get("", response_model=IncidentListResponse)
def list_incidents(params: Annotated[IncidentListParams, Depends()],
                   actor: Annotated[User, Depends(get_current_user)],
                   service: Annotated[IncidentService, Depends(get_service)]) -> IncidentListResponse:
    items, total = service.list_incidents(status=params.status, priority=params.priority,
                                          sort_by=params.sort_by, sort_order=params.sort_order,
                                          limit=params.limit, offset=params.offset)
    logger.info("incident.list actor_id=%s total=%s", actor.id, total)
    return IncidentListResponse(items=[IncidentResponse.model_validate(i) for i in items],
                                total=total, limit=params.limit, offset=params.offset)

@router.get("/{incident_id}", response_model=IncidentResponse)
def get_incident(incident_id: int, actor: Annotated[User, Depends(get_current_user)],
                 service: Annotated[IncidentService, Depends(get_service)]) -> IncidentResponse:
    incident = service.get_incident(incident_id)
    return IncidentResponse.model_validate(incident)

@router.patch("/{incident_id}", response_model=IncidentResponse)
def update_incident(incident_id: int, body: IncidentUpdate,
                    actor: Annotated[User, Depends(require_role(Role.ANALYST))],
                    service: Annotated[IncidentService, Depends(get_service)]) -> IncidentResponse:
    incident = service.update_incident(incident_id, body, actor)
    logger.info("incident.updated id=%s status=%s priority=%s", incident.id, incident.status.value, incident.priority.value)
    return IncidentResponse.model_validate(incident)

@router.delete("/{incident_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_incident(incident_id: int, actor: Annotated[User, Depends(require_role(Role.ANALYST))],
                    service: Annotated[IncidentService, Depends(get_service)]) -> Response:
    service.delete_incident(incident_id, actor)
    logger.info("incident.deleted id=%s", incident_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.get("/{incident_id}/history", response_model=list[PriorityHistoryResponse])
def get_priority_history(incident_id: int, actor: Annotated[User, Depends(get_current_user)],
                         service: Annotated[IncidentService, Depends(get_service)]) -> list[PriorityHistoryResponse]:
    history = service.get_priority_history(incident_id)
    return [PriorityHistoryResponse.model_validate(h) for h in history]
