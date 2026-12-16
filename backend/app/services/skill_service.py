import uuid

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.skill import Skill
from app.repositories.skill_repository import SkillRepository
from app.schemas.skill import SkillCreate, SkillUpdate


class SkillConflictError(Exception):
    pass


class SkillService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = SkillRepository(db)

    def create_skill(self, data: SkillCreate) -> Skill:
        if self.repository.get_by_name(data.name) is not None:
            raise SkillConflictError("A skill with this name already exists")
        skill = Skill(name=data.name, category=data.category, description=data.description)
        try:
            return self.repository.create(skill)
        except IntegrityError as error:
            self.db.rollback()
            raise SkillConflictError("A skill with this name already exists") from error

    def get_skills(self) -> list[Skill]:
        return self.repository.get_all()

    def get_skill(self, skill_id: uuid.UUID) -> Skill | None:
        return self.repository.get_by_id(skill_id)

    def update_skill(self, skill_id: uuid.UUID, data: SkillUpdate) -> Skill | None:
        skill = self.repository.get_by_id(skill_id)
        if skill is None:
            return None
        values = data.model_dump(exclude_unset=True)
        if "name" in values:
            duplicate = self.repository.get_by_name(str(values["name"]))
            if duplicate is not None and duplicate.id != skill_id:
                raise SkillConflictError("A skill with this name already exists")
        if not values:
            return skill
        try:
            return self.repository.update(skill, values)
        except IntegrityError as error:
            self.db.rollback()
            raise SkillConflictError("A skill with this name already exists") from error

    def delete_skill(self, skill_id: uuid.UUID) -> bool:
        skill = self.repository.get_by_id(skill_id)
        if skill is None:
            return False
        if self.repository.has_references(skill_id):
            raise SkillConflictError("Skill is referenced by employees or project requirements")
        try:
            self.repository.delete(skill)
        except IntegrityError as error:
            self.db.rollback()
            raise SkillConflictError(
                "Skill is referenced by employees or project requirements"
            ) from error
        return True
