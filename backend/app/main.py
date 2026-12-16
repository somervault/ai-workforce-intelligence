from fastapi import FastAPI
from app.api.employee_skill import router as employee_skill_router
from app.api.workforce import router as workforce_router
from app.api.employee import router as employee_router
from app.api.employee_external_identity import router as employee_external_identity_router
from app.api.employee_project import router as employee_project_router
from app.api.project_requirement import router as project_requirement_router
from app.api.project import router as project_router
from app.api.skill import router as skill_router
from app.api.task import router as task_router
from app.config.settings import settings

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
)

app.include_router(employee_router)
app.include_router(employee_external_identity_router)
app.include_router(employee_project_router)
app.include_router(employee_skill_router)
app.include_router(project_router)
app.include_router(project_requirement_router)
app.include_router(skill_router)
app.include_router(task_router)
app.include_router(workforce_router)


@app.get("/")
def root():
    return {"message": f"{settings.app_name} API is running 🚀"}
