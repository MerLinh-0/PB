from typing import Literal

from fastapi import FastAPI, status, HTTPException
from datetime import datetime
from models import Project

app = FastAPI()

projects: dict[int, Project] = {
    1: Project(
        id=1,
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
        added_at=datetime(2025, 10, 12, 10, 30),
    ),
    2: Project(
        id=2,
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
        added_at=datetime(2025, 11, 5, 14, 15),
    ),
    3: Project(
        id=3,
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
        added_at=datetime(2026, 1, 20, 9, 0),
    ),
}
next_id = len(projects) + 1

@app.get("/", status_code=status.HTTP_200_OK)
async def root ():
    """Główna strona API zwracająca powitanie"""
    return {"message": "Witaj w Portfolio Data Science API"}

@app.get("/api/projects", response_model=list[Project], status_code=status.HTTP_200_OK)
async def get_projects(technology: str | None = None, sort_by_rating: Literal["asc", "desc"] | None = None):
    """Zwraca listę projektów z opcjonalnym filtrowaniem po technologii i sortowaniem po ocenie (malejąco lub rosnąco)"""
    result = list(projects.values())
    if technology:
        result = [project for project in result if technology.lower() in [tech.lower() for tech in project.technologies]]

    if sort_by_rating == "asc":
        result.sort(key=lambda x: x.rating)
    elif sort_by_rating == "desc":
        result.sort(key=lambda x: x.rating, reverse=True)

    return result

@app.get("/api/projects/count", status_code=status.HTTP_200_OK)
async def get_projects_count():
    """Zwraca liczbę wszystkich projektów"""
    return {"count": len(projects)}

@app.get("/api/projects/{project_id}", response_model=Project, status_code=status.HTTP_200_OK)
async def get_project(project_id: int):
    """Zwraca szczegóły projektu o podanym ID"""
    project = projects.get(project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Projekt nie znaleziony")
    return project

@app.get("/api/technologies", response_model=list[str], status_code=status.HTTP_200_OK)
async def get_technologies():
    """Zwraca listę unikalnych technologii użytych we wszystkich projektach"""
    technologies = set()
    for project in projects.values():
        technologies.update(project.technologies)
    return sorted(list(technologies))

@app.post("/api/projects", response_model=Project, status_code=status.HTTP_201_CREATED)
async def create_project(project: Project):
    """Tworzy nowy projekt i dodaje go do listy projektów"""
    global next_id
    new_project = project.model_copy(
        update={
            "id": next_id,
            "added_at": datetime.now()
        }
    )
    if new_project.name.lower() in [p.name.lower() for p in projects.values()]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Projekt o takiej nazwie już istnieje")
    projects[next_id] = new_project
    next_id += 1
    return new_project

@app.put("/api/projects/{project_id}", response_model=Project, status_code=status.HTTP_200_OK)
async def update_project(project_id: int, project: Project):
    """Aktualizuje istniejący projekt o podanym ID"""
    current_project = projects.get(project_id)
    if not current_project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Projekt nie znaleziony")

    for pid, p in projects.items():
        if p.name.lower() == project.name.lower() and pid != project_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Projekt o takiej nazwie już istnieje")

    updated_project = project.model_copy(
        update={
            "id": project_id,
            "added_at": current_project.added_at
        }
    )
    projects[project_id] = updated_project
    return updated_project

@app.delete("/api/projects/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(project_id: int):
    """Usuwa projekt o podanym ID"""
    if project_id not in projects:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Projekt nie znaleziony")
    del projects[project_id]
    return None
