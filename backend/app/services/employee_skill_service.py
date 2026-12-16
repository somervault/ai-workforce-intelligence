import uuid

from sqlalchemy.orm import Session

from app.models.employee import Employee
from app.models.employee_skill import EmployeeSkill
from app.models.skill import Skill
from app.repositories.employee_skill_repository import EmployeeSkillRepository
from app.schemas.employee_skill import EmployeeSkillUpsert


class EmployeeSkillService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = EmployeeSkillRepository(db)

    def upsert_skill(
        self, employee_id: uuid.UUID, skill_id: uuid.UUID, data: EmployeeSkillUpsert
    ) -> EmployeeSkill:
        self._ensure_employee_exists(employee_id)
        self._ensure_skill_exists(skill_id)
        return self.repository.upsert(
            employee_id, skill_id, data.proficiency, data.years_experience
        )

    def get_skill(self, employee_id: uuid.UUID, skill_id: uuid.UUID) -> EmployeeSkill | None:
        self._ensure_employee_exists(employee_id)
        self._ensure_skill_exists(skill_id)
        return self.repository.get(employee_id, skill_id)

    def get_employee_skills(self, employee_id: uuid.UUID) -> list[EmployeeSkill]:
        self._ensure_employee_exists(employee_id)
        return self.repository.get_by_employee_id(employee_id)

    def delete_skill(self, employee_id: uuid.UUID, skill_id: uuid.UUID) -> bool:
        self._ensure_employee_exists(employee_id)
        self._ensure_skill_exists(skill_id)
        employee_skill = self.repository.get(employee_id, skill_id)
        if employee_skill is None:
            return False
        self.repository.delete(employee_skill)
        return True

    def _ensure_employee_exists(self, employee_id: uuid.UUID) -> None:
        if self.db.get(Employee, employee_id) is None:
            raise ValueError("Employee not found")

    def _ensure_skill_exists(self, skill_id: uuid.UUID) -> None:
        if self.db.get(Skill, skill_id) is None:
            raise ValueError("Skill not found")
