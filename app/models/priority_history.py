from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.clock import utcnow
from app.db.base import Base
from app.models.incident import Priority

if TYPE_CHECKING:
    from app.models.incident import Incident
    from app.models.user import User


class PriorityHistory(Base):
    __tablename__ = "priority_history"
    id: Mapped[int] = mapped_column(primary_key=True)
    incident_id: Mapped[int] = mapped_column(ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False, index=True)
    old_priority: Mapped[Priority] = mapped_column(Enum(Priority), nullable=False)
    new_priority: Mapped[Priority] = mapped_column(Enum(Priority), nullable=False)
    changed_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    changed_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, nullable=False)
    incident: Mapped["Incident"] = relationship(back_populates="priority_history")
    changed_by: Mapped["User"] = relationship()
