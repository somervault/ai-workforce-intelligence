# Database Design

This document describes the schema implemented in the SQLAlchemy models and Alembic revisions. It does not describe proposed future tables or guarantees that are not present in the code.

## Tables

| Table | Purpose and key fields |
| --- | --- |
| departments | Department name (unique), optional description, created_at, updated_at |
| employees | Unique employee_code and email, name, designation, required department_id, timestamps |
| projects | Name, description, status, optional start and end dates, timestamps |
| employee_projects | Employee/project composite primary key, role, assigned_at |
| tasks | Required project_id, title, description, status, priority, optional assigned employee and due date, timestamps |
| employee_external_identities | Employee, provider, external identifier and login, status, verification time, timestamps |

## Relationships and constraints

- A department can have many employees; each employee has one required department.
- Employees and projects have a many-to-many relationship through employee_projects.
- A project can have many tasks. A task may be unassigned or assigned to one employee.
- Task assignment rules in the service layer require the employee to be assigned to the task's project.
- An employee may retain multiple historical external identity mappings. Database checks limit provider to jira or github and status to active, inactive, or deleted.
- Partial unique indexes permit only one active mapping for a provider/external ID pair and one active mapping per employee/provider pair.
- Employee code and email are unique. Department names are unique.

The current schema does not include created_by or updated_by audit users, general soft-delete fields, tenant IDs, skills, certifications, cached AI results, or calendar and messaging integrations.

## Migrations and deletion behavior

Schema changes belong in backend/migrations/versions and are applied with Alembic. The API does not apply migrations automatically at startup.

Foreign keys do not currently define a general cascade policy. Deleting rows that are still referenced can fail at the database layer; consistent API conflict responses are listed in the roadmap. Do not assume that a failed delete removes dependent data.

Most API and workforce tests use in-memory SQLite for speed. GitHub Actions separately applies the migration chain to a clean PostgreSQL 16 database.
