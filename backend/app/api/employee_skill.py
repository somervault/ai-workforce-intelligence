import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.employee_skill import EmployeeSkillResponse, EmployeeSkillUpsert
from app.services.employee_skill_service import EmployeeSkillService

router = APIRouter(tags=["employee-skills"])
DbSession = Annotated[Session, Depends(get_db)]


@router.put("/employees/{employee_id}/skills/{skill_id}", response_model=EmployeeSkillResponse)
def upsert_employee_skill(
    employee_id: uuid.UUID,
    skill_id: uuid.UUID,
    data: EmployeeSkillUpsert,
    db: DbSession,
) -> EmployeeSkillResponse:
    try:
        return EmployeeSkillService(db).upsert_skill(employee_id, skill_id, data)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@router.get("/employees/{employee_id}/skills/{skill_id}", response_model=EmployeeSkillResponse)
def get_employee_skill(
    employee_id: uuid.UUID, skill_id: uuid.UUID, db: DbSession
) -> EmployeeSkillResponse:
    try:
        employee_skill = EmployeeSkillService(db).get_skill(employee_id, skill_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    if employee_skill is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Employee skill not found"
        )
    return employee_skill


@router.get("/employees/{employee_id}/skills", response_model=list[EmployeeSkillResponse])
def get_employee_skills(employee_id: uuid.UUID, db: DbSession) -> list[EmployeeSkillResponse]:
    try:
        return EmployeeSkillService(db).get_employee_skills(employee_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error


@router.delete("/employees/{employee_id}/skills/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_employee_skill(employee_id: uuid.UUID, skill_id: uuid.UUID, db: DbSession) -> None:
    try:
        deleted = EmployeeSkillService(db).delete_skill(employee_id, skill_id)
    except ValueError as error:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error)) from error
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Employee skill not found"
        )
