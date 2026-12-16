import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project_requirement import ProjectRequirement


class ProjectRequirementRepository:
    def __init__(self, db: Session):
        self.db = db

    def upsert(
        self,
        project_id: uuid.UUID,
        skill_id: uuid.UUID,
        min_proficiency: int,
        importance: str,
    ) -> ProjectRequirement:
        requirement = self.db.get(ProjectRequirement, (project_id, skill_id))
        if requirement is None:
            requirement = ProjectRequirement(
                project_id=project_id,
                skill_id=skill_id,
                min_proficiency=min_proficiency,
                importance=importance,
            )
            self.db.add(requirement)
        else:
            requirement.min_proficiency = min_proficiency
            requirement.importance = importance
        self.db.commit()
        self.db.refresh(requirement)
        return requirement

    def get(self, project_id: uuid.UUID, skill_id: uuid.UUID) -> ProjectRequirement | None:
        return self.db.get(ProjectRequirement, (project_id, skill_id))

    def get_by_project_id(self, project_id: uuid.UUID) -> list[ProjectRequirement]:
        statement = (
            select(ProjectRequirement)
            .where(ProjectRequirement.project_id == project_id)
            .order_by(ProjectRequirement.skill_id)
        )
        return list(self.db.scalars(statement))

    def delete(self, requirement: ProjectRequirement) -> None:
        self.db.delete(requirement)
        self.db.commit()
