# AI Workforce Intelligence

An API-focused MVP for reviewing assigned work across a team. The service combines internal tasks and projects with optional Jira and GitHub activity, then returns explainable workload scores and rule-based recommendations.

> **Project status:** this is an early backend MVP, not a production-ready workforce-management system. The API has no authentication or authorization. Do not expose it to the public internet or use real employee data in an untrusted environment.

## Problem and scope

Work and project data can be spread across several systems. This API brings a small set of those signals together so a manager can review task load, deadlines, and project assignments.

The project currently provides a FastAPI backend and PostgreSQL storage. It has no frontend. Workforce recommendations use deterministic rules; no machine-learning model or LLM is called. Activity scores describe recorded events and are not measures of employee productivity or performance.

## What works today

- Create, list, retrieve, update, and delete employees, projects, and tasks.
- Assign employees to projects and validate task assignments against those project assignments.
- Store Jira and GitHub identity mappings and verify them when provider credentials are configured.
- Analyze open work, priority, deadlines, active project assignments, and recently completed tasks.
- Optionally read Jira issues and GitHub commit, pull-request, and review activity.
- Return explainable workload classifications, factors, and deterministic recommendations.
- Seed repeatable demonstration data for five sample employees, four projects, eight assignments, and twelve tasks.
- Persist data in PostgreSQL and manage schema changes with Alembic.

Jira and GitHub are optional. Without credentials, workforce analysis uses internal data and reports the unavailable integrations. GitHub analysis is bounded to the five most recently updated organization repositories. External activity without an active employee mapping remains aggregate-only.

## Architecture and technology

The backend follows an API → service → repository → SQLAlchemy model → PostgreSQL layout. Optional external integrations are accessed through separate read-only client and service modules. See [the architecture guide](docs/ARCHITECTURE.md) and [the database design](docs/database-design.md).

- Python 3.12
- FastAPI and Pydantic
- SQLAlchemy 2.x and PostgreSQL
- Alembic migrations
- httpx for optional Jira and GitHub integrations
- pytest and Ruff for development checks

## Project layout

    backend/
      app/
        ai/             workforce analysis and scoring
        api/            FastAPI route modules
        config/         environment-backed settings
        database/       SQLAlchemy engine and sessions
        integrations/   Jira and GitHub clients and services
        models/         database tables and relationships
        repositories/   database access
        schemas/        request and response validation
        services/       application rules
        tests/          API, integration, seed, and scoring tests
        seed_demo_data.py
      migrations/       Alembic configuration and revisions
      requirements.txt
      requirements-dev.txt
    docs/
      ARCHITECTURE.md
      ROADMAP.md
      database-design.md
    .github/
      ISSUE_TEMPLATE/
      workflows/
    .env.example
    Dockerfile
    docker-compose.yml
    README.md

## Requirements

For a local Python setup:

- Python 3.12
- PostgreSQL 14 or newer
- psql or another way to create a database

For the container setup:

- Docker Engine or Docker Desktop
- Docker Compose v2

## Run locally with Python

From the repository root, create a virtual environment, install development dependencies, and copy the environment template:

    py -3.12 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -r backend/requirements-dev.txt
    Copy-Item .env.example backend/.env

Edit backend/.env and replace the database password placeholder with a unique local value. Create the PostgreSQL database if it does not exist:

    psql -U postgres -c "CREATE DATABASE ai_workforce_intelligence;"

Then run the migration, load the optional demo data, and start the API:

    Set-Location backend
    python -m alembic upgrade head
    python -m app.seed_demo_data
    python -m uvicorn app.main:app --reload

The API is at http://127.0.0.1:8000. Interactive API documentation is at http://127.0.0.1:8000/docs.

For Bash, activate the environment with source .venv/bin/activate and copy the template with cp .env.example backend/.env. Run the same Python commands from the backend directory.

Migrations are not applied automatically when the API starts. Apply them explicitly after creating a database.

## Run with Docker Compose

Compose uses a repository-root .env file. From the repository root:

    Copy-Item .env.example .env

Replace the database password placeholder in .env, then build the API image and start PostgreSQL:

    docker compose build api
    docker compose up -d db

Apply the schema, start the API, and optionally load demo data:

    docker compose run --rm api python -m alembic upgrade head
    docker compose up -d api
    docker compose run --rm api python -m app.seed_demo_data

The API is published on 127.0.0.1 using API_PORT, which defaults to 8000. The PostgreSQL port is not published to the host. The database data is kept in a named volume when containers are stopped with docker compose down. The command docker compose down -v deletes that local database volume.

## Environment configuration

Pydantic Settings reads environment variables and a .env file in the current working directory. For a local Python run, put the file in backend/.env and start the application from backend. Docker Compose reads the repository-root .env and passes its values to the container.

| Variables | Required | Purpose |
| --- | --- | --- |
| APP_NAME, APP_VERSION, ENVIRONMENT | Yes | API metadata and environment label |
| DATABASE_HOST, DATABASE_PORT, DATABASE_NAME, DATABASE_USER, DATABASE_PASSWORD | Yes | PostgreSQL connection |
| SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES | Yes | Reserved starter settings; authentication is not implemented or enabled |
| JIRA_BASE_URL, JIRA_EMAIL, JIRA_API_TOKEN | No | Enable Jira analysis and account verification when all are set |
| GITHUB_API_BASE_URL, GITHUB_TOKEN, GITHUB_ORG | No | Enable GitHub analysis and user verification when all are set |
| JIRA_REQUEST_TIMEOUT_SECONDS, GITHUB_REQUEST_TIMEOUT_SECONDS | No | External request timeouts |
| WORKFORCE_* | No | Analysis window, scoring weights, thresholds, and result limits |
| OPENAI_API_KEY, GEMINI_API_KEY | No | Unused starter settings; this MVP does not call an LLM |
| API_PORT | No | Docker Compose host port; defaults to 8000 |

The example file contains placeholders, not working credentials. Keep real .env files out of commits.

## API endpoints

The API uses UUID path parameters. FastAPI returns interactive OpenAPI documentation at /docs.

| Area | Routes |
| --- | --- |
| Status | GET / |
| Employees | POST and GET /employees; GET, PUT, and DELETE /employees/{employee_id} |
| Projects | POST and GET /projects; GET, PUT, and DELETE /projects/{project_id} |
| Tasks | POST and GET /tasks; GET, PUT, and DELETE /tasks/{task_id}; GET /projects/{project_id}/tasks; GET /employees/{employee_id}/tasks |
| Project assignments | POST and DELETE /projects/{project_id}/employees/{employee_id}; GET /projects/{project_id}/employees; GET /employees/{employee_id}/projects |
| External identities | POST and GET /employees/{employee_id}/external-identities; GET /external-identities/{mapping_id}; POST /external-identities/{mapping_id}/verify; DELETE /external-identities/{mapping_id} deactivates the mapping |
| Workforce analysis | GET /workforce/analysis |

There is no department CRUD route. Employee creation requires an existing department ID; the demo seed creates departments. A task can only be assigned to an employee assigned to the same project.

## Screenshots

The repository does not yet include a screenshot from a running application. This marked placeholder identifies where a maintainer can replace it with a capture of the interactive API docs.

![Placeholder for a screenshot of the running API documentation](docs/images/api-docs-placeholder.svg)

## Tests and code checks

From the backend directory, install development dependencies and run:

    python -m pytest app/tests -q
    python -m ruff check app migrations
    python -m ruff format --check app migrations

The tests use in-memory SQLite for CRUD and workforce analysis and mock Jira and GitHub calls. They do not connect to PostgreSQL or require provider credentials. Application settings are loaded during import, so copy .env.example to backend/.env before testing locally if the required settings are not already in your environment. GitHub Actions also applies Alembic migrations to a clean PostgreSQL 16 service before running the suite.

## Current limitations

- No authentication or authorization is implemented. Employee and workforce data endpoints are currently unauthenticated.
- There is no frontend, deployment configuration, monitoring, or production operations guide.
- Workforce scores and recommendations are rule-based and should be used as discussion prompts, not employee evaluations.
- The list endpoints do not currently provide pagination.
- External analysis has bounded repository/result retrieval but no API for selecting a specific Jira project or GitHub repository.

See [the roadmap](docs/ROADMAP.md) for concrete work items based on the current code.

## Contributing

Bug reports, focused feature proposals, and pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) for setup, tests, coding conventions, and pull-request guidance. Issue forms are available for [bugs](.github/ISSUE_TEMPLATE/bug_report.yml) and [feature requests](.github/ISSUE_TEMPLATE/feature_request.yml).

## Security

Do not expose this API to untrusted networks or use it with real employee data until authentication, authorization, and deployment controls have been implemented. See [SECURITY.md](SECURITY.md) for reporting guidance and the current security scope.

## License

This project's original code and documentation are licensed under the [MIT License](LICENSE). Third-party dependencies retain their own licenses and notices; consult the package distributions for their terms.
