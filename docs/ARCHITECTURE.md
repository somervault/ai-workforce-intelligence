# Architecture

## Current application

This repository contains a Python backend MVP. It does not contain a web frontend, a machine-learning model, an LLM workflow, authentication service, Redis cache, or integrations with ServiceNow, Slack, or Google Calendar.

The runtime follows these paths:

    HTTP client
      -> FastAPI route
        -> application service
          -> repository
            -> SQLAlchemy model
              -> PostgreSQL

Workforce analysis uses a service that reads internal records, calls configured read-only Jira and GitHub integrations when enabled, and passes internal task data to a deterministic scoring module.

    GET /workforce/analysis
      -> workforce API route
        -> WorkforceActivityService
          -> WorkforceActivityRepository
          -> optional JiraService and GitHubService
          -> scoring and recommendation rules
        -> response schemas

The Jira client uses Jira Cloud REST APIs. The GitHub client uses GitHub REST APIs. Provider tokens are read from environment-backed settings. Integration failures are logged without returning provider response bodies or credentials. External activity that cannot be mapped to an employee remains aggregate-only.

## Code organization

- app/api contains FastAPI route modules and HTTP error translation.
- app/schemas contains Pydantic request and response schemas.
- app/services contains business rules and transaction orchestration.
- app/repositories contains database reads and writes.
- app/models contains SQLAlchemy mappings.
- app/integrations contains httpx clients, response validation, and provider services.
- app/ai contains workforce analysis data access, scoring, result schemas, and recommendations.
- migrations contains Alembic configuration and versioned schema changes.
- app/tests contains API, service, seed, and integration-mock tests.

There is no department CRUD route; the demonstration seed creates the departments needed by its sample employees.

## Data and validation flow

Employee creation requires a department. Task assignment requires an existing project and, when assigned, an employee who is assigned to that same project. Request schemas validate enum values, lengths, UUIDs, dates, and email syntax. Database constraints enforce primary keys, foreign keys, uniqueness, and active external-identity mappings.

The API starts with configuration loaded through Pydantic Settings from the environment and a .env file in the current working directory. Database migrations are run explicitly with Alembic; startup does not mutate the schema.

## Persistence

PostgreSQL is the application database. Database sessions are created by app/database/session.py and supplied to routes through FastAPI dependencies. Tests use in-memory SQLite for most CRUD and workforce scenarios. The CI workflow separately applies the migration chain to a clean PostgreSQL database.

See [Database Design](database-design.md) for the implemented tables and constraints.

## Current boundaries

- All API routes are unauthenticated. There is no user identity, tenant boundary, or role check.
- External integrations are optional and used for read-only analysis and identity verification.
- Workforce classifications and recommendations are deterministic rules, not AI or employee-performance assessments.
- Collection endpoints do not yet support pagination.
- The API root is a simple status response, not a database readiness check.
