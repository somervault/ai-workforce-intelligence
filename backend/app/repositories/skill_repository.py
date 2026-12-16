import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.employee_skill import EmployeeSkill
from app.models.project_requirement import ProjectRequirement
from app.models.skill import Skill


class SkillRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, skill: Skill) -> Skill:
        self.db.add(skill)
        self.db.commit()
        self.db.refresh(skill)
        return skill

    def get_all(self) -> list[Skill]:
        return list(self.db.scalars(select(Skill).order_by(Skill.name)))

    def get_by_id(self, skill_id: uuid.UUID) -> Skill | None:
        return self.db.get(Skill, skill_id)

    def get_by_name(self, name: str) -> Skill | None:
        statement = select(Skill).where(func.lower(Skill.name) == name.lower())
        return self.db.scalar(statement)

    def update(self, skill: Skill, values: dict[str, object]) -> Skill:
        for field, value in values.items():
            setattr(skill, field, value)
        self.db.commit()
        self.db.refresh(skill)
        return skill

    def has_references(self, skill_id: uuid.UUID) -> bool:
        employee_skill = self.db.scalar(
            select(EmployeeSkill.skill_id).where(EmployeeSkill.skill_id == skill_id).limit(1)
        )
        project_requirement = self.db.scalar(
            select(ProjectRequirement.skill_id)
            .where(ProjectRequirement.skill_id == skill_id)
            .limit(1)
        )
        return employee_skill is not None or project_requirement is not None

    def delete(self, skill: Skill) -> None:
        self.db.delete(skill)
        self.db.commit()
