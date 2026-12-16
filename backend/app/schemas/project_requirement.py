import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

RequirementImportance = Literal["required", "preferred"]


class ProjectRequirementUpsert(BaseModel):
    min_proficiency: int = Field(ge=1, le=5)
    importance: RequirementImportance


class ProjectRequirementResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    project_id: uuid.UUID
    skill_id: uuid.UUID
    min_proficiency: int
    importance: RequirementImportance
    updated_at: datetime
