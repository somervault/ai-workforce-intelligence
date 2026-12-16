import unittest
import uuid

from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.employee_skill import upsert_employee_skill
from app.api.project_requirement import upsert_project_requirement
from app.api.skill import (
    create_skill,
    delete_skill,
    get_skill,
    get_skills,
    update_skill,
)
from app.database.base import Base
from app.models.department import Department
from app.models.employee import Employee
from app.models.employee_skill import EmployeeSkill  # noqa: F401
from app.models.project import Project
from app.models.project_requirement import ProjectRequirement  # noqa: F401
from app.models.skill import Skill  # noqa: F401
from app.schemas.employee_skill import EmployeeSkillUpsert
from app.schemas.project_requirement import ProjectRequirementUpsert
from app.schemas.skill import SkillCreate, SkillUpdate

test_engine = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
)
TestSessionLocal = sessionmaker(bind=test_engine, autocommit=False, autoflush=False)


class TestSkillAPI(unittest.TestCase):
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
        self.project = Project(name="Platform upgrade", status="planned")
        self.db.add_all([self.employee, self.project])
        self.db.commit()
        self.db.refresh(self.employee)
        self.db.refresh(self.project)

    def tearDown(self) -> None:
        self.db.close()

    @staticmethod
    def skill_data(name: str = "Python") -> SkillCreate:
        return SkillCreate(name=name, category="Programming", description="Python development")

    def test_skill_crud_routes(self) -> None:
        created = create_skill(self.skill_data(), self.db)
        assert created.name == "Python"
        assert created.category == "Programming"

        listed = get_skills(self.db)
        assert [skill.id for skill in listed] == [created.id]
        assert get_skill(created.id, self.db).id == created.id

        updated = update_skill(created.id, SkillUpdate(name="Python 3", description=None), self.db)
        assert updated.name == "Python 3"
        assert updated.description is None

        assert delete_skill(created.id, self.db) is None
        with self.assertRaises(HTTPException) as error:
            get_skill(created.id, self.db)
        assert error.exception.status_code == 404

    def test_duplicate_names_and_missing_skill_routes(self) -> None:
        first = create_skill(self.skill_data("Python"), self.db)
        second = create_skill(self.skill_data("Rust"), self.db)

        with self.assertRaises(HTTPException) as error:
            create_skill(self.skill_data("pYtHoN"), self.db)
        assert error.exception.status_code == 409

        with self.assertRaises(HTTPException) as error:
            update_skill(second.id, SkillUpdate(name="PYTHON"), self.db)
        assert error.exception.status_code == 409

        missing_id = uuid.uuid4()
        with self.assertRaises(HTTPException) as error:
            get_skill(missing_id, self.db)
        assert error.exception.status_code == 404
        with self.assertRaises(HTTPException) as error:
            update_skill(missing_id, SkillUpdate(name="Go"), self.db)
        assert error.exception.status_code == 404
        with self.assertRaises(HTTPException) as error:
            delete_skill(missing_id, self.db)
        assert error.exception.status_code == 404
        assert get_skills(self.db) == [first, second]

    def test_delete_referenced_skill_returns_conflict(self) -> None:
        employee_skill = create_skill(self.skill_data("Python"), self.db)
        project_skill = create_skill(self.skill_data("Rust"), self.db)
        upsert_employee_skill(
            self.employee.id,
            employee_skill.id,
            EmployeeSkillUpsert(proficiency=4),
            self.db,
        )
        upsert_project_requirement(
            self.project.id,
            project_skill.id,
            ProjectRequirementUpsert(min_proficiency=3, importance="required"),
            self.db,
        )

        for skill in (employee_skill, project_skill):
            with self.assertRaises(HTTPException) as error:
                delete_skill(skill.id, self.db)
            assert error.exception.status_code == 409


if __name__ == "__main__":
    unittest.main()
