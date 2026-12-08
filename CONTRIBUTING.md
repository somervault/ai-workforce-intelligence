# Contributing

Thanks for considering a contribution. This repository is a small FastAPI and PostgreSQL MVP; focused changes that match the current implementation are easiest to review.

## Before starting

1. Check the existing issues and pull requests for related work.
2. For larger changes, open a feature request or discussion first so the scope can be agreed.
3. Do not include credentials, real employee records, private integration data, or screenshots containing personal data.

## Fork, clone, and branch

1. Fork this repository on GitHub.
2. Clone your fork and add the original repository as upstream:

        git clone https://github.com/your-account/ai-workforce-intelligence.git
        cd ai-workforce-intelligence
        git remote add upstream https://github.com/somervault/ai-workforce-intelligence.git
3. Create a focused branch:

        git checkout -b fix/short-description

Use a descriptive branch name such as fix/task-assignment-validation or docs/setup-guide.

## Install and run

Use Python 3.12 and PostgreSQL 14 or newer, or follow the Docker Compose instructions in the README. For a local Python environment, run these commands from the repository root:

        py -3.12 -m venv .venv
        .\.venv\Scripts\Activate.ps1
        python -m pip install -r backend/requirements-dev.txt
        Copy-Item .env.example backend/.env

Edit backend/.env with a local database password and database settings. Never commit this file. Create the database, then run migrations and the API from the backend directory:

        psql -U postgres -c "CREATE DATABASE ai_workforce_intelligence;"
        Set-Location backend
        python -m alembic upgrade head
        python -m app.seed_demo_data
        python -m uvicorn app.main:app --reload

Migrations are explicit and should be applied before using database-backed routes.

## Tests and code checks

From the backend directory:

        python -m pytest app/tests -q
        python -m ruff check app migrations
        python -m ruff format --check app migrations

Tests should be deterministic and must not contact real Jira or GitHub services. Use the existing httpx mocks and SQLite fixtures where they fit. The CI workflow also tests migrations against a clean PostgreSQL 16 service.

## Coding conventions

- Keep the existing API → service → repository → model layers.
- Validate request data in Pydantic schemas and keep business rules in services.
- Use SQLAlchemy expressions and parameters; do not build SQL from user-provided strings.
- Add an Alembic migration for database schema changes. Do not edit an existing migration to change an already-applied schema.
- Add tests for changed behavior, including failure paths and validation boundaries.
- Keep integration errors bounded and avoid logging credentials, request bodies, or employee details.
- Document only behavior verified in code or tests. Scores are discussion aids, not performance measures.
- Run Ruff lint and format checks before submitting.

## Pull requests and review

Open a pull request against main. Describe the problem, the change, and how it was checked. Mention database migrations and security or privacy effects. Include screenshots only when they help explain a user-visible change and contain no sensitive data.

GitHub Actions runs linting, formatting, Python compilation, migrations, and tests. A project maintainer reviews the change and may request revisions. A passing workflow is required for review but does not by itself approve or merge a pull request. No response-time or merge-time commitment is currently published.
