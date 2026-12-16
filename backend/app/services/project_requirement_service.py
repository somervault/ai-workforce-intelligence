import uuid

from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.project_requirement import ProjectRequirement
from app.models.skill import Skill
from app.repositories.project_requirement_repository import ProjectRequirementRepository
from app.schemas.project_requirement import ProjectRequirementUpsert


class ProjectRequirementService:
    def __init__(self, db: Session):
        self.db = db
        self.repository = ProjectRequirementRepository(db)

    def upsert_requirement(
        self, project_id: uuid.UUID, skill_id: uuid.UUID, data: ProjectRequirementUpsert
    ) -> ProjectRequirement:
        self._ensure_project_exists(project_id)
        self._ensure_skill_exists(skill_id)
        return self.repository.upsert(project_id, skill_id, data.min_proficiency, data.importance)

    def get_requirement(
        self, project_id: uuid.UUID, skill_id: uuid.UUID
    ) -> ProjectRequirement | None:
        self._ensure_project_exists(project_id)
        self._ensure_skill_exists(skill_id)
        return self.repository.get(project_id, skill_id)

    def get_project_requirements(self, project_id: uuid.UUID) -> list[ProjectRequirement]:
        self._ensure_project_exists(project_id)
        return self.repository.get_by_project_id(project_id)

    def delete_requirement(self, project_id: uuid.UUID, skill_id: uuid.UUID) -> bool:
        self._ensure_project_exists(project_id)
        self._ensure_skill_exists(skill_id)
        requirement = self.repository.get(project_id, skill_id)
        if requirement is None:
            return False
        self.repository.delete(requirement)
        return True

    def _ensure_project_exists(self, project_id: uuid.UUID) -> None:
        if self.db.get(Project, project_id) is None:
            raise ValueError("Project not found")

    def _ensure_skill_exists(self, skill_id: uuid.UUID) -> None:
        if self.db.get(Skill, skill_id) is None:
            raise ValueError("Skill not found")
