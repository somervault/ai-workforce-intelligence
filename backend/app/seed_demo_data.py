"""Insert or refresh a small, repeatable workforce demonstration dataset."""

from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.models.department import Department
from app.models.employee import Employee
from app.models.employee_project import EmployeeProject
from app.models.project import Project
from app.models.task import Task


EMPLOYEES = (
    ("DEMO-001", "Priya", "Sharma", "priya.sharma@example.com", "Senior Engineer", "Engineering"),
    ("DEMO-002", "Arjun", "Rao", "arjun.rao@example.com", "Product Analyst", "Product"),
    ("DEMO-003", "Maya", "Patel", "maya.patel@example.com", "Software Engineer", "Engineering"),
    ("DEMO-004", "Rohan", "Iyer", "rohan.iyer@example.com", "QA Engineer", "Engineering"),
    ("DEMO-005", "Leena", "Das", "leena.das@example.com", "Product Designer", "Product"),
)

PROJECTS = (
    ("Platform Reliability", "active", "Reliability improvements for the core platform."),
    ("Customer Analytics", "active", "Customer usage reporting and analytics work."),
    ("Mobile Release", "active", "Quality and release readiness for the mobile app."),
    ("Data Governance", "planned", "Planned data quality and ownership work."),
)

ASSIGNMENTS = (
    ("DEMO-001", "Platform Reliability", "Technical lead"),
    ("DEMO-001", "Customer Analytics", "Contributor"),
    ("DEMO-001", "Mobile Release", "Contributor"),
    ("DEMO-002", "Platform Reliability", "Analyst"),
    ("DEMO-002", "Customer Analytics", "Analyst"),
    ("DEMO-003", "Customer Analytics", "Contributor"),
    ("DEMO-004", "Mobile Release", "QA"),
    ("DEMO-005", "Customer Analytics", "Designer"),
)

# Due offsets are relative to the seed date, so overdue and upcoming examples
# remain useful whenever the script is run.
TASKS = (
    ("Resolve checkout outage", "Platform Reliability", "DEMO-001", "in_progress", "critical", -3),
    ("Restore payment queue", "Platform Reliability", "DEMO-001", "todo", "critical", -1),
    ("Patch payment retries", "Platform Reliability", "DEMO-001", "in_progress", "high", 2),
    ("Harden release pipeline", "Mobile Release", "DEMO-001", "todo", "high", 5),
    ("Review incident runbook", "Customer Analytics", "DEMO-001", "todo", "medium", 14),
    ("Audit event schema", "Customer Analytics", "DEMO-002", "in_progress", "medium", 2),
    ("Document analytics contracts", "Customer Analytics", "DEMO-002", "todo", "medium", 4),
    ("Add usage report", "Customer Analytics", "DEMO-002", "todo", "medium", 14),
    ("Refine dashboard query", "Platform Reliability", "DEMO-002", "todo", "medium", None),
    ("Check onboarding funnel", "Customer Analytics", "DEMO-003", "todo", "low", 14),
    ("Verify mobile sign-in", "Mobile Release", "DEMO-004", "todo", "medium", None),
    ("Review analytics layout", "Customer Analytics", "DEMO-005", "todo", "high", 14),
)


def seed_demo_data(db: Session, today: date | None = None) -> None:
    """Create the sample departments, people, projects, assignments, and tasks."""
    seed_date = today or date.today()
    try:
        departments: dict[str, Department] = {}
        for name in {employee[5] for employee in EMPLOYEES}:
            department = db.scalar(select(Department).where(Department.name == name))
            if department is None:
                department = Department(name=name, description=f"{name} demo department")
                db.add(department)
            departments[name] = department
        db.flush()

        employees_by_code: dict[str, Employee] = {}
        for code, first, last, email, designation, department_name in EMPLOYEES:
            employee = db.scalar(select(Employee).where(Employee.employee_code == code))
            if employee is None:
                employee = db.scalar(select(Employee).where(Employee.email == email))
            if employee is None:
                employee = Employee(employee_code=code)
                db.add(employee)
            employee.employee_code = code
            employee.first_name = first
            employee.last_name = last
            employee.email = email
            employee.designation = designation
            employee.department_id = departments[department_name].id
            employees_by_code[code] = employee
        db.flush()

        projects_by_name: dict[str, Project] = {}
        for name, status, description in PROJECTS:
            project = db.scalar(select(Project).where(Project.name == name))
            if project is None:
                project = Project(name=name)
                db.add(project)
            project.status = status
            project.description = description
            project.start_date = (
                seed_date + timedelta(days=30)
                if status == "planned"
                else seed_date - timedelta(days=30)
            )
            projects_by_name[name] = project
        db.flush()

        for employee_code, project_name, role in ASSIGNMENTS:
            employee = employees_by_code[employee_code]
            project = projects_by_name[project_name]
            assignment = db.get(EmployeeProject, (employee.id, project.id))
            if assignment is None:
                db.add(
                    EmployeeProject(
                        employee_id=employee.id,
                        project_id=project.id,
                        role=role,
                    )
                )
            else:
                assignment.role = role

        for title, project_name, employee_code, status, priority, due_offset in TASKS:
            project = projects_by_name[project_name]
            task = db.scalar(select(Task).where(Task.title == title))
            if task is None:
                task = Task(title=title)
                db.add(task)
            task.project_id = project.id
            task.assigned_employee_id = employees_by_code[employee_code].id
            task.status = status
            task.priority = priority
            task.description = "Internal demonstration task; no external activity is fabricated."
            task.due_date = (
                seed_date + timedelta(days=due_offset) if due_offset is not None else None
            )

        db.commit()
    except Exception:
        db.rollback()
        raise


def main() -> None:
    with SessionLocal() as db:
        seed_demo_data(db)
        print("Demo data is ready: 5 employees, 4 projects, and 12 tasks.")


if __name__ == "__main__":
    main()
