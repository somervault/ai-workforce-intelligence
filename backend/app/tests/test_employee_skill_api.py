import unittest
import uuid

from fastapi import HTTPException
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.employee_skill import (
    delete_employee_skill,
    get_employee_skill,
    get_employee_skills,
    upsert_employee_skill,
)
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.department import Department
from app.models.employee import Employee
from app.models.employee_skill import EmployeeSkill  # noqa: F401
from app.models.project import Project  # noqa: F401
from app.models.project_requirement import ProjectRequirement  # noqa: F401
from app.models.skill import Skill
from app.schemas.employee_skill import EmployeeSkillUpsert

test_engine = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
)
TestSessionLocal = sessionmaker(bind=test_engine, autocommit=False, autoflush=False)


class TestEmployeeSkillAPI(unittest.TestCase):
    def setUp(self) -> None:
        Base.metadata.drop_all(bind=test_engine)
        Base.metadata.create_all(bind=test_engine)
        self.db: Session = TestSessionLocal()
        department = Department(name="Engineering")
        self.employee = Employee(
            employee_code="EMP-001",
            first_name="Ada",
            last_name="Lovelace",
            email="ada@example.com",
            designation="Engineer",
            department=department,
        )
        self.skill = Skill(name="Python")
        self.db.add_all([self.employee, self.skill])
        self.db.commit()
        self.db.refresh(self.employee)
        self.db.refresh(self.skill)

    def tearDown(self) -> None:
        self.db.close()

    def test_employee_skill_upsert_read_list_and_delete_routes(self) -> None:
        created = upsert_employee_skill(
            self.employee.id,
            self.skill.id,
            EmployeeSkillUpsert(proficiency=3, years_experience=2.5),
            self.db,
        )
        assert created.proficiency == 3
        assert created.years_experience == 2.5
        assert get_employee_skill(self.employee.id, self.skill.id, self.db).proficiency == 3
        assert get_employee_skills(self.employee.id, self.db) == [created]

        updated = upsert_employee_skill(
            self.employee.id,
            self.skill.id,
            EmployeeSkillUpsert(proficiency=5, years_experience=None),
            self.db,
        )
        assert updated.proficiency == 5
        assert updated.years_experience is None
        assert get_employee_skill(self.employee.id, self.skill.id, self.db).proficiency == 5

        assert delete_employee_skill(self.employee.id, self.skill.id, self.db) is None
        assert get_employee_skills(self.employee.id, self.db) == []
        with self.assertRaises(HTTPException) as error:
            get_employee_skill(self.employee.id, self.skill.id, self.db)
        assert error.exception.status_code == 404

    def test_missing_employee_skill_and_assignment_return_404(self) -> None:
        missing_id = uuid.uuid4()
        data = EmployeeSkillUpsert(proficiency=2)

        with self.assertRaises(HTTPException) as error:
            upsert_employee_skill(missing_id, self.skill.id, data, self.db)
        assert error.exception.status_code == 404
        with self.assertRaises(HTTPException) as error:
            upsert_employee_skill(self.employee.id, missing_id, data, self.db)
        assert error.exception.status_code == 404
        with self.assertRaises(HTTPException) as error:
            get_employee_skills(missing_id, self.db)
        assert error.exception.status_code == 404
        with self.assertRaises(HTTPException) as error:
            get_employee_skill(missing_id, self.skill.id, self.db)
        assert error.exception.status_code == 404
        with self.assertRaises(HTTPException) as error:
            get_employee_skill(self.employee.id, missing_id, self.db)
        assert error.exception.status_code == 404
        with self.assertRaises(HTTPException) as error:
            delete_employee_skill(missing_id, self.skill.id, self.db)
        assert error.exception.status_code == 404
        with self.assertRaises(HTTPException) as error:
            delete_employee_skill(self.employee.id, missing_id, self.db)
        assert error.exception.status_code == 404
        with self.assertRaises(HTTPException) as error:
            delete_employee_skill(self.employee.id, self.skill.id, self.db)
        assert error.exception.status_code == 404

    def test_employee_skill_proficiency_and_experience_validation(self) -> None:
        for proficiency in (0, 6):
            with self.assertRaises(ValidationError):
                EmployeeSkillUpsert(proficiency=proficiency)
        with self.assertRaises(ValidationError):
            EmployeeSkillUpsert(proficiency=3, years_experience=-0.1)

        app.dependency_overrides[get_db] = lambda: self.db
        try:
            response = TestClient(app).put(
                f"/employees/{self.employee.id}/skills/{self.skill.id}",
                json={"proficiency": 0},
            )
        finally:
            app.dependency_overrides.pop(get_db, None)
        assert response.status_code == 422


if __name__ == "__main__":
    unittest.main()
