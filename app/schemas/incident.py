from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.incident import IncidentStatus, Priority


class IncidentCreate(BaseModel):
    title: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=10)
    priority: Priority = Priority.MEDIUM

class IncidentUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=5, max_length=200)
    description: Optional[str] = Field(None, min_length=10)
    status: Optional[IncidentStatus] = None
    priority: Optional[Priority] = None

class IncidentResponse(BaseModel):
    id: int
    title: str
    description: str
    status: IncidentStatus
    priority: Priority
    reporter_id: int
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class IncidentListResponse(BaseModel):
    items: list[IncidentResponse]
    total: int
    limit: int
    offset: int

class IncidentListParams(BaseModel):
    status: Optional[IncidentStatus] = None
    priority: Optional[Priority] = None
    sort_by: Literal["created_at", "updated_at", "priority", "status", "title"] = "created_at"
    sort_order: Literal["asc", "desc"] = "desc"
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)

class PriorityHistoryResponse(BaseModel):
    id: int
    incident_id: int
    old_priority: Priority
    new_priority: Priority
    changed_by_id: int
    changed_at: datetime
    model_config = ConfigDict(from_attributes=True)
