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
    return {"message": "Witaj w Portfolio Data Scence API"}

@app.get("/api/projects", response_model=Project, status_code=status.HTTP_200_OK)
async def get_projects():
    return projects

@app.get("/api/projects/{project_id}", response_model=Project, status_code=status.HTTP_200_OK)
async def get_project(project_id: int):
    project = projects.get(project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return project

@app.post("/api/projects", status_code=status.HTTP_201_CREATED)
async def create_project(project: Project):
    global next_id
    new_project = project.model_copy(
        update={
            "id": next_id,
            "added_at": datetime.now()
        }
    )
    projects[next_id] = new_project
    next_id += 1
    return new_project