import pytest
from httpx import AsyncClient


SAMPLE_PROJECT = {
    "name": "System rekomendacji filmów",
    "description": "Algorytm collaborative filtering oparty na rozkładzie macierzy.",
    "technologies": ["Python", "NumPy", "SciPy", "FastAPI"],
    "problem_statement": "Personalizacja oferty treści dla użytkowników platformy VOD.",
    "repository_url": "https://github.com/example/recommender",
    "rating": 5,
}


@pytest.mark.asyncio
async def test_root_endpoint(client: AsyncClient):
    response = await client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Witaj w Portfolio Data Science API"}


@pytest.mark.asyncio
async def test_create_and_get_project(client: AsyncClient):
    create_res = await client.post("/api/projects", json=SAMPLE_PROJECT)
    assert create_res.status_code == 201
    data = create_res.json()
    assert data["name"] == SAMPLE_PROJECT["name"]
    assert data["id"] == 1

    get_res = await client.get(f"/api/projects/{data['id']}")
    assert get_res.status_code == 200
    assert get_res.json()["name"] == SAMPLE_PROJECT["name"]


@pytest.mark.asyncio
async def test_create_duplicate_project_returns_409(client: AsyncClient):
    await client.post("/api/projects", json=SAMPLE_PROJECT)
    dup_res = await client.post("/api/projects", json=SAMPLE_PROJECT)
    assert dup_res.status_code == 409


@pytest.mark.asyncio
async def test_create_invalid_project_returns_422(client: AsyncClient):
    invalid_payload = {**SAMPLE_PROJECT, "rating": 99}
    res = await client.post("/api/projects", json=invalid_payload)
    assert res.status_code == 422


@pytest.mark.asyncio
async def test_get_nonexistent_project_returns_404(client: AsyncClient):
    res = await client.get("/api/projects/9999")
    assert res.status_code == 404


@pytest.mark.asyncio
async def test_list_projects_pagination_filtering_sorting(client: AsyncClient):
    p1 = {**SAMPLE_PROJECT, "name": "Projekt A", "technologies": ["Python"], "rating": 3}
    p2 = {**SAMPLE_PROJECT, "name": "Projekt B", "technologies": ["Python", "SQL"], "rating": 5}
    p3 = {**SAMPLE_PROJECT, "name": "Projekt C", "technologies": ["R"], "rating": 4}

    await client.post("/api/projects", json=p1)
    await client.post("/api/projects", json=p2)
    await client.post("/api/projects", json=p3)

    # Filtrowanie po technologii + sortowanie malejące
    res = await client.get("/api/projects?technology=Python&sort_by_rating=desc")
    assert res.status_code == 200
    items = res.json()
    assert len(items) == 2
    assert items[0]["name"] == "Projekt B"
    assert items[1]["name"] == "Projekt A"

    # Paginacja
    res_paginated = await client.get("/api/projects?skip=1&limit=1")
    assert len(res_paginated.json()) == 1


@pytest.mark.asyncio
async def test_update_project(client: AsyncClient):
    create_res = await client.post("/api/projects", json=SAMPLE_PROJECT)
    project_id = create_res.json()["id"]

    updated_payload = {**SAMPLE_PROJECT, "name": "Zaktualizowany System Rekomendacji", "rating": 4}
    put_res = await client.put(f"/api/projects/{project_id}", json=updated_payload)
    assert put_res.status_code == 200
    assert put_res.json()["name"] == "Zaktualizowany System Rekomendacji"
    assert put_res.json()["rating"] == 4


@pytest.mark.asyncio
async def test_delete_project(client: AsyncClient):
    create_res = await client.post("/api/projects", json=SAMPLE_PROJECT)
    project_id = create_res.json()["id"]

    del_res = await client.delete(f"/api/projects/{project_id}")
    assert del_res.status_code == 204

    get_res = await client.get(f"/api/projects/{project_id}")
    assert get_res.status_code == 404


@pytest.mark.asyncio
async def test_projects_count_and_technologies(client: AsyncClient):
    await client.post("/api/projects", json=SAMPLE_PROJECT)

    count_res = await client.get("/api/projects/count")
    assert count_res.status_code == 200
    assert count_res.json() == {"count": 1}

    tech_res = await client.get("/api/technologies")
    assert tech_res.status_code == 200
    assert tech_res.json() == ["FastAPI", "NumPy", "Python", "SciPy"]

    