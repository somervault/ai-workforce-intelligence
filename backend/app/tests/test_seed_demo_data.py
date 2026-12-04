import unittest
from datetime import UTC, datetime

from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.ai.workforce_activity_repository import WorkforceActivityRepository
from app.ai.workforce_activity_service import WorkforceActivityService
from app.database.base import Base
from app.models.department import Department
from app.models.employee import Employee
from app.models.employee_project import EmployeeProject
from app.models.project import Project
from app.models.task import Task
from app.seed_demo_data import seed_demo_data


test_engine = create_engine(
    "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
)
TestSessionLocal = sessionmaker(bind=test_engine, autocommit=False, autoflush=False)


class TestSeedDemoData(unittest.TestCase):
    def setUp(self) -> None:
        Base.metadata.drop_all(bind=test_engine)
        Base.metadata.create_all(bind=test_engine)
        self.db: Session = TestSessionLocal()

    def tearDown(self) -> None:
        self.db.close()

    def test_seed_is_repeatable_and_demonstrates_workload_classes(self) -> None:
        seed_demo_data(self.db)
        seed_demo_data(self.db)

        assert self.db.scalar(select(func.count()).select_from(Department)) == 2
        assert self.db.scalar(select(func.count()).select_from(Employee)) == 5
        assert self.db.scalar(select(func.count()).select_from(Project)) == 4
        assert self.db.scalar(select(func.count()).select_from(EmployeeProject)) == 8
        assert self.db.scalar(select(func.count()).select_from(Task)) == 12

        analysis = WorkforceActivityService(
            WorkforceActivityRepository(self.db)
        ).analyze(datetime.now(UTC))
        classifications = {employee.classification for employee in analysis.employees}
        assert classifications == {"overloaded", "balanced", "underloaded"}
