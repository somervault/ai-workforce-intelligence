import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, Float, ForeignKey, Index, Integer, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.employee import Employee
    from app.models.skill import Skill


class EmployeeSkill(Base):
    __tablename__ = "employee_skills"
    __table_args__ = (
        CheckConstraint("proficiency BETWEEN 1 AND 5", name="ck_employee_skills_proficiency"),
        CheckConstraint(
            "years_experience IS NULL OR years_experience >= 0",
            name="ck_employee_skills_years_experience",
        ),
        Index("ix_employee_skills_skill_id", "skill_id"),
    )

    employee_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("employees.id", ondelete="RESTRICT"),
        primary_key=True,
    )
    skill_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("skills.id", ondelete="RESTRICT"),
        primary_key=True,
    )
    proficiency: Mapped[int] = mapped_column(Integer, nullable=False)
    years_experience: Mapped[float | None] = mapped_column(Float, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    employee: Mapped["Employee"] = relationship(back_populates="employee_skills")
    skill: Mapped["Skill"] = relationship(back_populates="employee_skills")
