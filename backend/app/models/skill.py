import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Index, String, Text, func, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.employee_skill import EmployeeSkill
    from app.models.project_requirement import ProjectRequirement


class Skill(Base):
    __tablename__ = "skills"
    __table_args__ = (Index("uq_skills_name_lower", text("lower(name)"), unique=True),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    employee_skills: Mapped[list["EmployeeSkill"]] = relationship(
        back_populates="skill", passive_deletes="all"
    )
    project_requirements: Mapped[list["ProjectRequirement"]] = relationship(
        back_populates="skill", passive_deletes="all"
    )
