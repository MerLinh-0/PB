import pytest
from pydantic import ValidationError
from schemas import ProjectCreate


def test_valid_project_schema():
    project = ProjectCreate(
        name="  Klasyfikacja obrazów  ",
        description="Sieć konwolucyjna ResNet50.",
        technologies=["Python", "PyTorch", "Python"],  # duplikat powinien zostać odfiltrowany
        problem_statement="Rozpoznawanie wad na linii produkcyjnej.",
        repository_url="https://github.com/example/cv-project",
        rating=5,
    )
    assert project.name == "Klasyfikacja obrazów"
    assert project.technologies == ["Python", "PyTorch"]
    assert project.repository_url == "https://github.com/example/cv-project"


@pytest.mark.parametrize("invalid_rating", [0, 6, -1, 10])
def test_invalid_rating(invalid_rating):
    with pytest.raises(ValidationError):
        ProjectCreate(
            name="Test",
            description="Opis",
            technologies=["Python"],
            problem_statement="Problem",
            rating=invalid_rating,
        )


def test_empty_technologies():
    with pytest.raises(ValidationError):
        ProjectCreate(
            name="Test",
            description="Opis",
            technologies=[],
            problem_statement="Problem",
            rating=4,
        )


def test_too_many_technologies():
    with pytest.raises(ValidationError):
        ProjectCreate(
            name="Test",
            description="Opis",
            technologies=[f"Tech{i}" for i in range(11)],
            problem_statement="Problem",
            rating=4,
        )


def test_invalid_repository_url():
    with pytest.raises(ValidationError):
        ProjectCreate(
            name="Test",
            description="Opis",
            technologies=["Python"],
            problem_statement="Problem",
            repository_url="niepoprawny-adres-url",
            rating=4,
        )
