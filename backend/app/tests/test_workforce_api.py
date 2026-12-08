import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.base import Base
from app.database.session import get_db
from app.main import app
from app.models.department import Department
from app.models.employee import Employee


test_engine = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
)
TestSessionLocal = sessionmaker(bind=test_engine, autocommit=False, autoflush=False)


class TestWorkforceAPI(unittest.TestCase):
    def setUp(self) -> None:
        Base.metadata.drop_all(bind=test_engine)
        Base.metadata.create_all(bind=test_engine)
        self.db: Session = TestSessionLocal()
        department = Department(name="Engineering")
        self.db.add(
            Employee(
                employee_code="API-001",
                first_name="Taylor",
                last_name="Morgan",
                email="taylor.morgan@example.com",
                designation="Engineer",
                department=department,
            )
        )
        self.db.commit()

        def override_get_db():
            yield self.db

        app.dependency_overrides[get_db] = override_get_db

    def tearDown(self) -> None:
        app.dependency_overrides.pop(get_db, None)
        self.db.close()

    def test_analysis_endpoint_works_without_external_credentials(self) -> None:
        with (
            patch("app.api.workforce.settings.jira_base_url", ""),
            patch("app.api.workforce.settings.jira_email", ""),
            patch("app.api.workforce.settings.jira_api_token", ""),
            patch("app.api.workforce.settings.github_token", ""),
            patch("app.api.workforce.settings.github_org", ""),
            TestClient(app) as client,
        ):
            response = client.get("/workforce/analysis")

        assert response.status_code == 200
        body = response.json()
        assert body["employees"][0]["classification"] == "underloaded"
        assert body["employees"][0]["recommendations"]
        assert body["unattributed_external_activity"]["unavailable_sources"] == ["jira", "github"]
        assert "not measures of employee productivity or performance" in body["interpretation_note"]
