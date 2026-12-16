import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.employee_skill import EmployeeSkill


class EmployeeSkillRepository:
    def __init__(self, db: Session):
        self.db = db

    def upsert(
        self,
        employee_id: uuid.UUID,
        skill_id: uuid.UUID,
        proficiency: int,
        years_experience: float | None,
    ) -> EmployeeSkill:
        employee_skill = self.db.get(EmployeeSkill, (employee_id, skill_id))
        if employee_skill is None:
            employee_skill = EmployeeSkill(
                employee_id=employee_id,
                skill_id=skill_id,
                proficiency=proficiency,
                years_experience=years_experience,
            )
            self.db.add(employee_skill)
        else:
            employee_skill.proficiency = proficiency
            employee_skill.years_experience = years_experience
        self.db.commit()
        self.db.refresh(employee_skill)
        return employee_skill

    def get(self, employee_id: uuid.UUID, skill_id: uuid.UUID) -> EmployeeSkill | None:
        return self.db.get(EmployeeSkill, (employee_id, skill_id))

    def get_by_employee_id(self, employee_id: uuid.UUID) -> list[EmployeeSkill]:
        statement = (
            select(EmployeeSkill)
            .where(EmployeeSkill.employee_id == employee_id)
            .order_by(EmployeeSkill.skill_id)
        )
        return list(self.db.scalars(statement))

    def delete(self, employee_skill: EmployeeSkill) -> None:
        self.db.delete(employee_skill)
        self.db.commit()
