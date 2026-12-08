# Security Policy

## Current scope

The current application has no authentication or authorization. Its employee, task, project, identity-mapping, and workforce-analysis routes are unauthenticated. Do not expose the service to untrusted networks or use real employee data until access controls and deployment protections are added.

The project does not claim that the application is secure or production-ready. No release versions or supported release branches have been published; security fixes, if any, target the current main branch.

## Reporting a vulnerability

Please do not publish exploit details or sensitive data in a public issue. If GitHub private vulnerability reporting is available for this repository, use it. Otherwise, contact the [repository owner through GitHub](https://github.com/somervault) and include a concise description and steps to reproduce.

The project has no published response-time commitment. Please allow maintainers to investigate before disclosing technical details publicly.

## Safe configuration

- Keep real credentials in an untracked .env file or a deployment secret store.
- Do not use the example values as production credentials.
- Configure Jira and GitHub only with trusted HTTPS API origins and appropriately scoped tokens.
- The Docker Compose setup is intended for local development and binds the API to loopback by default.
