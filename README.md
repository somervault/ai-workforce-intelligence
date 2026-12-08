# AI Workforce Intelligence

A FastAPI backend MVP for understanding how assigned work is distributed across a team. It combines internal task and project data with optional Jira and GitHub activity, then returns explainable workload scores, classifications, and practical recommendations.

## Problem

Teams often have task and project data spread across systems, making it hard to spot overloaded employees, upcoming deadline pressure, or available capacity. This API summarizes those signals in one response so a manager can review and discuss the current workload.

Scores are operational signals. Activity scores describe recorded task and external-system events; they are not measures of employee productivity or performance.

## Features

- Employee, project, and task CRUD APIs
- Employee-project assignments and task assignment validation
- Jira and GitHub identity mappings with optional live verification
- Workload analysis for open tasks, priorities, overdue and upcoming deadlines, active projects, and recently completed tasks
- Optional Jira issue and GitHub commit, pull request, and review activity
- Underloaded, balanced, and overloaded classifications with explainable factors
- Rule-based recommendations for workload imbalance, overdue work, and high project allocation
- Repeat-safe demo data seed with five employees, four projects, and twelve tasks
- PostgreSQL persistence and Alembic migrations

Jira and GitHub are optional. Without credentials, analysis runs from internal data and reports the unavailable integrations. An identity mapping created without provider credentials remains inactive until it can be verified.

GitHub analysis is bounded to the five most recently updated organization repositories and at most WORKFORCE_EXTERNAL_MAX_RESULTS pull request review lookups per analysis request.

## Technology

- Python 3.12
- FastAPI and Pydantic
- SQLAlchemy 2.x
- PostgreSQL and psycopg2
- Alembic
- httpx for optional read-only Jira and GitHub integrations
- pytest for the test suite

## Architecture

    FastAPI routes
        -> services
            -> repositories
                -> SQLAlchemy models -> PostgreSQL
        -> workforce analysis service
            -> workload repository
            -> existing rule-based scoring engine
            -> optional Jira and GitHub services

## Project layout

    backend/
      app/
        ai/             workforce repository, scoring, schemas, and analysis service
        api/            FastAPI endpoints
        config/         environment-backed settings
        database/       PostgreSQL engine and session
        integrations/   optional Jira and GitHub clients and services
        models/         SQLAlchemy models
        repositories/   CRUD data access
        schemas/        request and response validation
        services/       CRUD and identity-mapping business logic
        tests/          API, integration, seed, and workforce tests
        seed_demo_data.py
      migrations/       Alembic environment and versioned migrations
      requirements.txt
      requirements-dev.txt
    docs/
      architecture.md
      database-design.md
    .env.example
    README.md

## Setup

### Requirements

- Python 3.12 or newer
- PostgreSQL 14 or newer
- psql or a PostgreSQL GUI to create the database

### Create the database and environment

From PowerShell at the repository root:

    psql -U postgres -c "CREATE DATABASE ai_workforce_intelligence;"
    Set-Location backend
    py -3.12 -m venv .venv
    & ./.venv/Scripts/Activate.ps1
    python -m pip install --upgrade pip
    python -m pip install -r requirements-dev.txt
    Copy-Item ../.env.example .env

Edit backend/.env with your PostgreSQL username and password. Use a unique local SECRET_KEY. The checked-in .env.example contains placeholders only.

### Apply migrations

Run from the backend directory after PostgreSQL is running and .env is configured:

    python -m alembic upgrade head

Migrations are not applied automatically when the application starts.

### Load demonstration data

    python -m app.seed_demo_data

The seed command can be run repeatedly. It refreshes the named demo records without creating duplicates. It creates two departments, five employees, four projects, eight project assignments, and twelve internal tasks. The task mix is designed to show overloaded, balanced, and underloaded classifications. It does not create Jira or GitHub events or identity mappings.

### Run the API

    python -m uvicorn app.main:app --reload

Open Swagger UI at http://127.0.0.1:8000/docs. The API root is http://127.0.0.1:8000/.

## Environment configuration

Copy .env.example to backend/.env. Settings are loaded from the current working directory.

| Variable | Required | Purpose |
| --- | --- | --- |
| APP_NAME, APP_VERSION, ENVIRONMENT | Yes | API metadata and environment |
| DATABASE_HOST, DATABASE_PORT, DATABASE_NAME, DATABASE_USER, DATABASE_PASSWORD | Yes | PostgreSQL connection |
| SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES | Yes | Reserved starter settings; authentication is not implemented |
| JIRA_BASE_URL, JIRA_EMAIL, JIRA_API_TOKEN | No | Enable Jira analysis and account verification when all are set |
| GITHUB_API_BASE_URL, GITHUB_TOKEN, GITHUB_ORG | No | Enable GitHub analysis and user verification when all are set |
| JIRA_REQUEST_TIMEOUT_SECONDS, GITHUB_REQUEST_TIMEOUT_SECONDS | No | External request timeout |
| WORKFORCE_* | No | Analysis window, score weights, thresholds, and result limits |
| OPENAI_API_KEY, GEMINI_API_KEY | No | Retained starter settings; not used by this MVP |

## API endpoints

Employee CRUD:
- POST /employees
- GET /employees and GET /employees/{employee_id}
- PUT /employees/{employee_id}
- DELETE /employees/{employee_id}

Project CRUD:
- POST /projects
- GET /projects and GET /projects/{project_id}
- PUT /projects/{project_id}
- DELETE /projects/{project_id}

Task CRUD:
- POST /tasks
- GET /tasks and GET /tasks/{task_id}
- PUT /tasks/{task_id}
- DELETE /tasks/{task_id}
- GET /projects/{project_id}/tasks
- GET /employees/{employee_id}/tasks

Employee-project assignments:
- POST or DELETE /projects/{project_id}/employees/{employee_id}
- GET /projects/{project_id}/employees
- GET /employees/{employee_id}/projects

External identity mappings:
- POST or GET /employees/{employee_id}/external-identities
- GET /external-identities/{mapping_id}
- POST /external-identities/{mapping_id}/verify
- DELETE /external-identities/{mapping_id} deactivates the mapping

Workforce analysis:
- GET /workforce/analysis

Employee creation requires an existing department ID; the demo seed creates departments. Task assignment requires the employee to be assigned to the task's project. Creating an external identity with credentials verifies it immediately; without credentials it is saved as inactive and can be verified later.

## Example workforce analysis

The endpoint returns one item per employee plus aggregate external activity. Scores below are illustrative:

    {
      "generated_at": "2026-12-04T10:00:00Z",
      "analysis_start_date": "2026-11-04",
      "configuration": {
        "window_days": 30,
        "due_soon_days": 7,
        "open_task_weight": 45,
        "due_date_weight": 25,
        "active_project_weight": 20,
        "completion_relief_weight": 10,
        "internal_activity_weight": 35,
        "jira_activity_weight": 30,
        "github_activity_weight": 35,
        "underloaded_threshold": 35,
        "overloaded_threshold": 70,
        "external_max_results": 25
      },
      "employees": [
        {
          "employee": {
            "id": "e4e58fb6-b193-4ab6-9f6c-b6f732a3d991",
            "employee_code": "DEMO-001",
            "first_name": "Priya",
            "last_name": "Sharma",
            "designation": "Senior Engineer"
          },
          "workload_score": 90,
          "activity_score": 35,
          "classification": "overloaded",
          "component_scores": {
            "open_task_score": 45,
            "due_date_pressure_score": 25,
            "active_project_load_score": 20,
            "completion_relief_score": 0,
            "internal_task_activity_score": 35,
            "jira_activity_score": 0,
            "github_activity_score": 0
          },
          "raw_counts": {
            "assigned_open_tasks": 5,
            "priority_weight_total": 16,
            "overdue_tasks": 2,
            "due_soon_tasks": 2,
            "active_project_assignments": 3,
            "completed_tasks_in_window": 0,
            "internal_task_events_in_window": 10,
            "jira_activity_events": 0,
            "github_activity_events": 0
          },
          "factors": [
            "Workload score is 90 from priority-weighted task, due-date, project, and completion inputs.",
            "2 overdue open task(s) increase due-date pressure.",
            "2 open task(s) are due soon."
          ],
          "recommendations": [
            "Consider redistributing open tasks across the team.",
            "Review deadlines for the employee's overdue tasks.",
            "Review the employee's active project assignments."
          ],
          "scoring_version": "workforce-v1"
        }
      ],
      "unattributed_external_activity": {
        "jira_issue_count": 0,
        "jira_activity_score": 0,
        "github_commit_count": 0,
        "github_pull_request_count": 0,
        "github_review_count": 0,
        "github_activity_score": 0,
        "unavailable_sources": ["jira", "github"],
        "factors": [
          "Unmapped external activity remains aggregate-only and is not attributed to employees.",
          "JIRA activity is unavailable and was not included.",
          "GITHUB activity is unavailable and was not included."
        ]
      },
      "interpretation_note": "Activity scores represent recorded task and external-system activity. They are not measures of employee productivity or performance.",
      "scoring_version": "workforce-v1"
    }

## Tests

From the backend directory:

    python -m pytest app/tests -q

The tests use in-memory SQLite for CRUD and workforce analysis; a running PostgreSQL instance is not required for the suite.

## Future scope

- Add authentication and role-based access
- Support selecting or filtering external projects and repositories
- Add richer team-level summaries and configurable recommendation rules
- Add deployment and operational monitoring

This MVP intentionally does not train a machine-learning model or call an LLM. Recommendations are deterministic rules, and the scores should be used as discussion prompts rather than performance judgments.

## MVP implementation status

The backend MVP work completed in this repository includes:

- Correct workforce-analysis dependency wiring through the existing repository layer.
- Optional Jira and GitHub analysis with logged integration failures and unavailable-source reporting.
- Offline-safe identity mapping: mappings remain inactive until verified when provider credentials are absent.
- Rule-based overload, overdue-work, underload, and high-project-allocation recommendations. Activity scores are explicitly not productivity or performance measures.
- Bounded, time-windowed GitHub activity retrieval and PostgreSQL URL handling for special characters.
- Repeat-safe internal demo data for five employees, four projects, eight assignments, and twelve tasks. No synthetic Jira or GitHub activity is seeded.
- Added workforce API and seed tests, plus development test dependencies and a complete environment template.

No database schema changes were needed. Static Python compilation, Git whitespace checks, the README example JSON, and the environment-template completeness check passed. The pytest suite was not run: the available environment had Python 3.15, and dependency installation was blocked while building native packages. PostgreSQL connectivity and Alembic migrations also remain unverified because PostgreSQL tools and a configured database were unavailable.

## License

This project's original code and documentation are licensed under the [MIT License](LICENSE). Third-party dependencies retain their own licenses and notices; consult the package distributions for their terms.
