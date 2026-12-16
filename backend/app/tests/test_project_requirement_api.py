import unittest
import uuid

from fastapi import HTTPException
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.project_requirement import (
    delete_project_requirement,
    get_project_requirement,
    get_project_requirements,
    upsert_project_requirement,
)
from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.department import Department  # noqa: F401
from app.models.employee import Employee  # noqa: F401
from app.models.employee_skill import EmployeeSkill  # noqa: F401
from app.models.project import Project
from app.models.project_requirement import ProjectRequirement  # noqa: F401
from app.models.skill import Skill
from app.schemas.project_requirement import ProjectRequirementUpsert

test_engine = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
)
TestSessionLocal = sessionmaker(bind=test_engine, autocommit=False, autoflush=False)


class TestProjectRequirementAPI(unittest.TestCase):
    def setUp(self) -> None:
        Base.metadata.drop_all(bind=test_engine)
        Base.metadata.create_all(bind=test_engine)
        self.db: Session = TestSessionLocal()
        self.project = Project(name="Platform upgrade", status="planned")
        self.skill = Skill(name="Python")
        self.db.add_all([self.project, self.skill])
        self.db.commit()
        self.db.refresh(self.project)
        self.db.refresh(self.skill)

    def tearDown(self) -> None:
        self.db.close()

    def test_project_requirement_upsert_read_list_and_delete_routes(self) -> None:
        created = upsert_project_requirement(
            self.project.id,
            self.skill.id,
            ProjectRequirementUpsert(min_proficiency=3, importance="preferred"),
            self.db,
        )
        assert created.min_proficiency == 3
        assert created.importance == "preferred"
        assert (
            get_project_requirement(self.project.id, self.skill.id, self.db).importance
            == "preferred"
        )
        assert get_project_requirements(self.project.id, self.db) == [created]

        updated = upsert_project_requirement(
            self.project.id,
            self.skill.id,
            ProjectRequirementUpsert(min_proficiency=5, importance="required"),
            self.db,
        )
        assert updated.min_proficiency == 5
        assert updated.importance == "required"
        assert get_project_requirement(self.project.id, self.skill.id, self.db).min_proficiency == 5

        assert delete_project_requirement(self.project.id, self.skill.id, self.db) is None
        assert get_project_requirements(self.project.id, self.db) == []
        with self.assertRaises(HTTPException) as error:
            get_project_requirement(self.project.id, self.skill.id, self.db)
        assert error.exception.status_code == 404

    def test_missing_project_skill_and_requirement_return_404(self) -> None:
        missing_id = uuid.uuid4()
        data = ProjectRequirementUpsert(min_proficiency=2, importance="required")

        with self.assertRaises(HTTPException) as error:
            upsert_project_requirement(missing_id, self.skill.id, data, self.db)
        assert error.exception.status_code == 404
        with self.assertRaises(HTTPException) as error:
            upsert_project_requirement(self.project.id, missing_id, data, self.db)
        assert error.exception.status_code == 404
        with self.assertRaises(HTTPException) as error:
            get_project_requirements(missing_id, self.db)
        assert error.exception.status_code == 404
        with self.assertRaises(HTTPException) as error:
            get_project_requirement(missing_id, self.skill.id, self.db)
        assert error.exception.status_code == 404
        with self.assertRaises(HTTPException) as error:
            get_project_requirement(self.project.id, missing_id, self.db)
        assert error.exception.status_code == 404
        with self.assertRaises(HTTPException) as error:
            delete_project_requirement(missing_id, self.skill.id, self.db)
        assert error.exception.status_code == 404
        with self.assertRaises(HTTPException) as error:
            delete_project_requirement(self.project.id, missing_id, self.db)
        assert error.exception.status_code == 404
        with self.assertRaises(HTTPException) as error:
            delete_project_requirement(self.project.id, self.skill.id, self.db)
        assert error.exception.status_code == 404

    def test_project_requirement_validation(self) -> None:
        for min_proficiency in (0, 6):
            with self.assertRaises(ValidationError):
                ProjectRequirementUpsert(min_proficiency=min_proficiency, importance="required")
        with self.assertRaises(ValidationError):
            ProjectRequirementUpsert(min_proficiency=3, importance="optional")

        app.dependency_overrides[get_db] = lambda: self.db
        try:
            response = TestClient(app).put(
                f"/projects/{self.project.id}/requirements/{self.skill.id}",
                json={"min_proficiency": 6, "importance": "required"},
            )
        finally:
            app.dependency_overrides.pop(get_db, None)
        assert response.status_code == 422


if __name__ == "__main__":
    unittest.main()
