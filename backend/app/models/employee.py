import uuid
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.department import Department
    from app.models.employee_external_identity import EmployeeExternalIdentity
    from app.models.employee_project import EmployeeProject
    from app.models.employee_skill import EmployeeSkill
    from app.models.task import Task


class Employee(Base):
    __tablename__ = "employees"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    employee_code: Mapped[str] = mapped_column(
        String(20),
        unique=True,
        nullable=False,
        index=True,
    )

    first_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    last_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
    )

    designation: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    department_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("departments.id"),
        nullable=False,
    )

    department: Mapped["Department"] = relationship(back_populates="employees")
    project_assignments: Mapped[list["EmployeeProject"]] = relationship(
        back_populates="employee",
    )
    assigned_tasks: Mapped[list["Task"]] = relationship(
        back_populates="assigned_employee",
    )
    external_identities: Mapped[list["EmployeeExternalIdentity"]] = relationship(
        back_populates="employee",
    )
    employee_skills: Mapped[list["EmployeeSkill"]] = relationship(back_populates="employee")

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    updated_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
