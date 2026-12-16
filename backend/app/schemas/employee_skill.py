import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EmployeeSkillUpsert(BaseModel):
    proficiency: int = Field(ge=1, le=5)
    years_experience: float | None = Field(default=None, ge=0)


class EmployeeSkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    employee_id: uuid.UUID
    skill_id: uuid.UUID
    proficiency: int
    years_experience: float | None
    updated_at: datetime
