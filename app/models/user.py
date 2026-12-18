import enum
from typing import TYPE_CHECKING

from sqlalchemy import Enum, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.incident import Incident


class Role(str, enum.Enum):
    EMPLOYEE = "EMPLOYEE"
    ANALYST = "ANALYST"

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    login: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    role: Mapped[Role] = mapped_column(Enum(Role), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    reported_incidents: Mapped[list["Incident"]] = relationship(back_populates="reporter", cascade="all, delete-orphan")
