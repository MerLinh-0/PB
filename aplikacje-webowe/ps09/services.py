from datetime import datetime
from typing import Literal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from exceptions import ProjectNotFoundException
from models import ProjectDB, TechnologyDB
from schemas import ProjectCreate, ProjectUpdate


async def _get_or_create_technologies(db: AsyncSession, tech_names: list[str]) -> list[TechnologyDB]:
    """Pobiera istniejące technologie lub tworzy nowe w ramach bieżącej transakcji."""
    tech_objects: list[TechnologyDB] = []
    for name in tech_names:
        stmt = select(TechnologyDB).where(func.lower(TechnologyDB.name) == name.lower())
        result = await db.execute(stmt)
        tech_obj = result.scalar_one_or_none()
        if tech_obj is None:
            tech_obj = TechnologyDB(name=name)
            db.add(tech_obj)
            await db.flush()
        tech_objects.append(tech_obj)
    return tech_objects


async def get_projects(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100,
    technology: str | None = None,
    sort_by_rating: Literal["asc", "desc"] | None = None,
) -> list[ProjectDB]:
    stmt = select(ProjectDB)

    if technology:
        stmt = stmt.join(ProjectDB.technologies).where(
            func.lower(TechnologyDB.name) == technology.strip().lower()
        )

    if sort_by_rating == "asc":
        stmt = stmt.order_by(ProjectDB.rating.asc(), ProjectDB.id.asc())
    elif sort_by_rating == "desc":
        stmt = stmt.order_by(ProjectDB.rating.desc(), ProjectDB.id.asc())
    else:
        stmt = stmt.order_by(ProjectDB.id.asc())

    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    return list(result.scalars().unique().all())


async def get_projects_count(db: AsyncSession) -> int:
    stmt = select(func.count(ProjectDB.id))
    result = await db.execute(stmt)
    return result.scalar_one()


async def get_project_by_id(db: AsyncSession, project_id: int) -> ProjectDB:
    stmt = select(ProjectDB).where(ProjectDB.id == project_id)
    result = await db.execute(stmt)
    project = result.scalar_one_or_none()
    if project is None:
        raise ProjectNotFoundException(project_id)
    return project


async def get_all_technologies(db: AsyncSession) -> list[str]:
    stmt = select(TechnologyDB.name).order_by(TechnologyDB.name.asc())
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def create_project(db: AsyncSession, project_data: ProjectCreate) -> ProjectDB:
    await project_data.validate_unique_name(db)
    try:
        tech_objects = await _get_or_create_technologies(db, project_data.technologies)
        new_project = ProjectDB(
            name=project_data.name,
            description=project_data.description,
            problem_statement=project_data.problem_statement,
            repository_url=project_data.repository_url,
            rating=project_data.rating,
            added_at=datetime.now(),
            technologies=tech_objects,
        )
        db.add(new_project)
        await db.commit()
        await db.refresh(new_project)
        return new_project
    except Exception:
        await db.rollback()
        raise


async def update_project(db: AsyncSession, project_id: int, project_data: ProjectUpdate) -> ProjectDB:
    project = await get_project_by_id(db, project_id)
    await project_data.validate_unique_name(db, exclude_project_id=project_id)
    try:
        tech_objects = await _get_or_create_technologies(db, project_data.technologies)
        project.name = project_data.name
        project.description = project_data.description
        project.problem_statement = project_data.problem_statement
        project.repository_url = project_data.repository_url
        project.rating = project_data.rating
        project.technologies = tech_objects

        await db.commit()
        await db.refresh(project)
        return project
    except Exception:
        await db.rollback()
        raise


async def delete_project(db: AsyncSession, project_id: int) -> None:
    project = await get_project_by_id(db, project_id)
    try:
        await db.delete(project)
        await db.commit()
    except Exception:
        await db.rollback()
        raise


async def seed_initial_data(db: AsyncSession) -> None:
    """Wypełnia bazę danymi startowymi, jeśli jest pusta."""
    count = await get_projects_count(db)
    if count > 0:
        return

    initial_projects = [
        ProjectCreate(
            name="Predykcja odejść klientów (Churn Prediction)",
            description=(
                "Model klasyfikacyjny oparty na XGBoost przewidujący prawdopodobieństwo "
                "rezygnacji klientów z usług telekomunikacyjnych."
            ),
            technologies=["Python", "Scikit-learn", "XGBoost", "Pandas", "SQL"],
            problem_statement=(
                "Zmniejszenie wskaźnika rotacji klientów poprzez wczesną identyfikację "
                "segmentów wysokiego ryzyka."
            ),
            repository_url="https://github.com/example/churn-prediction",
            rating=5,
        ),
        ProjectCreate(
            name="Analiza sentymentu opinii produktowych",
            description=(
                "Pipeline NLP wykorzystujący modele transformerowe do automatycznej "
                "klasyfikacji recenzji klientów na pozytywne, neutralne i negatywne."
            ),
            technologies=["Python", "PyTorch", "Transformers", "FastAPI"],
            problem_statement=(
                "Automatyzacja monitoringu satysfakcji klientów na podstawie tysięcy "
                "opinii w sklepie internetowym."
            ),
            repository_url="https://github.com/example/sentiment-analysis",
            rating=4,
        ),
        ProjectCreate(
            name="Prognozowanie popytu w sieci sprzedaży",
            description=(
                "Analiza szeregów czasowych z użyciem Prophet i LightGBM do planowania "
                "stanów magazynowych w ujęciu tygodniowym."
            ),
            technologies=["Python", "Pandas", "LightGBM", "SQL", "Docker"],
            problem_statement=(
                "Ograniczenie strat wynikających z nadmiernych zapasów oraz braków "
                "towaru na półkach."
            ),
            repository_url="https://github.com/example/demand-forecasting",
            rating=5,
        ),
    ]

    for proj in initial_projects:
        await create_project(db, proj)

