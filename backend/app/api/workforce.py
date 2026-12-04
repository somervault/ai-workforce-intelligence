import logging
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.ai.workforce_activity_repository import WorkforceActivityRepository
from app.ai.workforce_activity_service import WorkforceActivityService
from app.ai.workforce_activity_schemas import WorkforceAnalysisResultDTO
from app.config.settings import settings
from app.database.session import get_db
from app.integrations.github_service import GitHubService
from app.integrations.jira_service import JiraService

router = APIRouter(prefix="/workforce", tags=["workforce"])
logger = logging.getLogger(__name__)

DbSession = Annotated[Session, Depends(get_db)]


def get_workforce_activity_service(db: DbSession) -> WorkforceActivityService:
    jira_service = None
    if all(value.strip() for value in (
        settings.jira_base_url,
        settings.jira_email,
        settings.jira_api_token,
    )):
        try:
            jira_service = JiraService()
        except Exception:
            logger.exception("Jira workforce integration could not be configured")

    github_service = None
    if all(value.strip() for value in (
        settings.github_api_base_url,
        settings.github_token,
        settings.github_org,
    )):
        try:
            github_service = GitHubService()
        except Exception:
            logger.exception("GitHub workforce integration could not be configured")

    return WorkforceActivityService(
        repository=WorkforceActivityRepository(db),
        jira_service=jira_service,
        github_service=github_service,
    )


WorkforceService = Annotated[
    WorkforceActivityService, Depends(get_workforce_activity_service)
]


@router.get("/analysis", response_model=WorkforceAnalysisResultDTO)
def get_workforce_analysis(service: WorkforceService) -> WorkforceAnalysisResultDTO:
    try:
        return service.analyze()
    finally:
        for source, integration_service in (
            ("Jira", service.jira_service),
            ("GitHub", service.github_service),
        ):
            close = getattr(integration_service, "close", None)
            if callable(close):
                try:
                    close()
                except Exception:
                    logger.exception("Could not close the %s client", source)
