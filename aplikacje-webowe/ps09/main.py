from contextlib import asynccontextmanager

from fastapi import FastAPI, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError

from database import AsyncSessionLocal, engine, init_db
from exceptions import (
    DuplicateProjectException,
    ProjectNotFoundException,
    duplicate_project_handler,
    project_not_found_handler,
    sqlalchemy_exception_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)
from routers.projects import router as projects_router
from services import seed_initial_data


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    async with AsyncSessionLocal() as session:
        await seed_initial_data(session)
    yield
    await engine.dispose()


app = FastAPI(
    title="Portfolio Data Science API",
    description="Asynchroniczne API do zarządzania portfolio projektów Data Science z bazą danych SQLAlchemy.",
    version="2.0.0",
    lifespan=lifespan,
)

# Konfiguracja CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rejestracja custom exception handlers
app.add_exception_handler(ProjectNotFoundException, project_not_found_handler)
app.add_exception_handler(DuplicateProjectException, duplicate_project_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(SQLAlchemyError, sqlalchemy_exception_handler)
app.add_exception_handler(Exception, unhandled_exception_handler)

# Podpięcie routerów
app.include_router(projects_router)


@app.get("/", status_code=status.HTTP_200_OK, tags=["Root"])
async def root():
    """Główny punkt wejścia API."""
    return {"message": "Witaj w Portfolio Data Science API"}
