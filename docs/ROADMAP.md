# Roadmap

These proposals are based on gaps visible in the current code. They are candidate contributor work, not GitHub issues that have already been filed.

## Security and access

1. **Add authentication and route authorization.** All routes are currently unauthenticated. Define the intended identity provider and role model, then protect employee and workforce data before considering an internet-facing deployment. This requires maintainer input and is not a beginner task.
2. **Define data-retention and privacy behavior.** Employee records and external identity mappings currently have no tenant boundary or data-retention policy. Specify access, retention, and deletion expectations before adding more workforce data sources.

## API reliability

3. **Handle restricted deletes consistently.** Deleting a department, employee, or project that is referenced by other rows can fail at the database layer. Translate expected constraint conflicts into a documented API response and add tests for each reference case.
4. **Add pagination and filters to collection routes.** GET /employees, GET /projects, and GET /tasks currently return complete lists. Add stable ordering, bounded page sizes, and tests for empty and multi-page results. This is suitable for a contributor who knows FastAPI and SQLAlchemy.
5. **Add live and readiness endpoints.** The root route reports that the API process is running but does not check its database connection. Add separate process and database readiness checks and cover database failure behavior.

## Integrations and performance

6. **Allow scoped Jira projects and GitHub repositories.** Workforce analysis currently uses configured Jira and organization-level GitHub data, including a bounded selection of recent repositories. Add explicit source filters and tests that prove unrelated activity is excluded.
7. **Measure workforce-analysis query and response costs.** Add a repeatable fixture for larger teams, record query counts and response time, then optimize only where measurements show a bottleneck. Keep employee names and activity details out of benchmark output.

## Testing and documentation

8. **Add API-level validation and error-path tests.** The suite covers core CRUD, integrations, seed behavior, and scoring. Add route tests for malformed identifiers, duplicate constraints, invalid task-project assignments, and database failures. Good first issue for contributors familiar with pytest.
9. **Capture an accurate API documentation screenshot.** Replace the README placeholder with a screenshot from a running local API that contains no credentials or real employee data. Good first issue.
10. **Document migration rollback and recovery practice.** The repository contains Alembic upgrades and downgrades, but no recovery procedure for a failed local migration. Document a safe local workflow and its limitations. Good first issue.
