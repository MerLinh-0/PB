from typing import Literal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

import services
from database import get_db
from schemas import ProjectCreate, ProjectResponse, ProjectUpdate

router = APIRouter(prefix="/api", tags=["Portfolio"])


@router.get("/projects", response_model=list[ProjectResponse], status_code=status.HTTP_200_OK)
async def list_projects(
    skip: int = Query(default=0, ge=0, description="Liczba rekordów do pominięcia"),
    limit: int = Query(default=100, ge=1, le=500, description="Maksymalna liczba zwracanych rekordów"),
    technology: str | None = Query(default=None, description="Filtrowanie po nazwie technologii"),
    sort_by_rating: Literal["asc", "desc"] | None = Query(default=None, description="Sortowanie po ocenie"),
    db: AsyncSession = Depends(get_db),
):
    """Zwraca listę projektów z obsługą paginacji, filtrowania po technologii oraz sortowania."""
    return await services.get_projects(
        db=db,
        skip=skip,
        limit=limit,
        technology=technology,
        sort_by_rating=sort_by_rating,
    )


@router.get("/projects/count", status_code=status.HTTP_200_OK)
async def get_projects_count(db: AsyncSession = Depends(get_db)):
    """Zwraca całkowitą liczbę projektów w bazie danych."""
    count = await services.get_projects_count(db)
    return {"count": count}


@router.get("/projects/{project_id}", response_model=ProjectResponse, status_code=status.HTTP_200_OK)
async def get_project(project_id: int, db: AsyncSession = Depends(get_db)):
    """Zwraca szczegóły projektu o podanym ID."""
    return await services.get_project_by_id(db, project_id)


@router.post("/projects", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(project: ProjectCreate, db: AsyncSession = Depends(get_db)):
    """Dodaje nowy projekt do bazy danych."""
    return await services.create_project(db, project)


@router.put("/projects/{project_id}", response_model=ProjectResponse, status_code=status.HTTP_200_OK)
async def update_project(project_id: int, project: ProjectUpdate, db: AsyncSession = Depends(get_db)):
    """Aktualizuje istniejący projekt o podanym ID."""
    return await services.update_project(db, project_id, project)


@router.delete("/projects/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(project_id: int, db: AsyncSession = Depends(get_db)):
    """Usuwa projekt o podanym ID."""
    await services.delete_project(db, project_id)
    return None


@router.get("/technologies", response_model=list[str], status_code=status.HTTP_200_OK)
async def list_technologies(db: AsyncSession = Depends(get_db)):
    """Zwraca posortowaną listę unikalnych technologii używanych w projektach."""
    return await services.get_all_technologies(db)
