import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.skill import SkillCreate, SkillResponse, SkillUpdate
from app.services.skill_service import SkillConflictError, SkillService

router = APIRouter(prefix="/skills", tags=["skills"])
DbSession = Annotated[Session, Depends(get_db)]


@router.post("", response_model=SkillResponse, status_code=status.HTTP_201_CREATED)
def create_skill(skill_data: SkillCreate, db: DbSession) -> SkillResponse:
    try:
        return SkillService(db).create_skill(skill_data)
    except SkillConflictError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error


@router.get("", response_model=list[SkillResponse])
def get_skills(db: DbSession) -> list[SkillResponse]:
    return SkillService(db).get_skills()


@router.get("/{skill_id}", response_model=SkillResponse)
def get_skill(skill_id: uuid.UUID, db: DbSession) -> SkillResponse:
    skill = SkillService(db).get_skill(skill_id)
    if skill is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill not found")
    return skill


@router.put("/{skill_id}", response_model=SkillResponse)
def update_skill(skill_id: uuid.UUID, skill_data: SkillUpdate, db: DbSession) -> SkillResponse:
    try:
        skill = SkillService(db).update_skill(skill_id, skill_data)
    except SkillConflictError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error
    if skill is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill not found")
    return skill


@router.delete("/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_skill(skill_id: uuid.UUID, db: DbSession) -> None:
    try:
        deleted = SkillService(db).delete_skill(skill_id)
    except SkillConflictError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from error
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Skill not found")
