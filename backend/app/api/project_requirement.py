import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.project_requirement import (
    ProjectRequirementResponse,
    ProjectRequirementUpsert,
)
from app.services.project_requirement_service import ProjectRequirementService

router = APIRouter(tags=["project-requirements"])
DbSession = Annotated[Session, Depends(get_db)]


@router.put(
    "/projects/{project_id}/requirements/{skill_id}",
    response_model=ProjectRequirementResponse,
)
def upsert_project_requirement(
    project_id: uuid.UUID,
    skill_id: uuid.UUID,
    data: ProjectRequirementUpsert,
    db: DbSession,
) -> ProjectRequirementResponse:
    try:
        return ProjectRequirementService(db).upsert_requirement(project_id, skill_id, data)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@router.get(
    "/projects/{project_id}/requirements/{skill_id}",
    response_model=ProjectRequirementResponse,
)
def get_project_requirement(
    project_id: uuid.UUID, skill_id: uuid.UUID, db: DbSession
) -> ProjectRequirementResponse:
    try:
        requirement = ProjectRequirementService(db).get_requirement(project_id, skill_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    if requirement is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Project requirement not found"
        )
    return requirement


@router.get(
    "/projects/{project_id}/requirements",
    response_model=list[ProjectRequirementResponse],
)
def get_project_requirements(
    project_id: uuid.UUID, db: DbSession
) -> list[ProjectRequirementResponse]:
    try:
        return ProjectRequirementService(db).get_project_requirements(project_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@router.delete(
    "/projects/{project_id}/requirements/{skill_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_project_requirement(project_id: uuid.UUID, skill_id: uuid.UUID, db: DbSession) -> None:
    try:
        deleted = ProjectRequirementService(db).delete_requirement(project_id, skill_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Project requirement not found"
        )
