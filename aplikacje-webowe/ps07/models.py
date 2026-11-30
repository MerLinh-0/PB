from pydantic import BaseModel, Field, field_validator
from datetime import datetime


class Project(BaseModel):
    id: int | None = Field(default=None, ge=1)
    name: str = Field(min_length=1, max_length=200, examples=["Predykcja odejść klientów"])
    description: str = Field(min_length=1, max_length=2000, examples=["Model XGBoost do analizy churnu."])
    technologies: list[str] = Field(min_length=1, examples=[["Python", "Pandas", "XGBoost"]])
    problem_statement: str = Field(min_length=1, max_length=1000, examples=["Ograniczenie strat wynikających z nadmiernych zapasów oraz braków towaru na półkach."])
    repository_url: str | None = Field(default=None, examples=["https://github.com/example/demand-forecasting"])
    rating: int = Field(ge=1, le=5, examples=[5])
    added_at: datetime | None = Field(default=None)

    @field_validator("name", "description", "problem_statement")
    @classmethod
    def validate_not_empty(cls, value: str):
        clean = value.strip()
        if not clean:
            raise ValueError("Pole nie może być puste")
        return clean

    @field_validator("technologies")
    @classmethod
    def validate_technologies(cls, value: list[str]):
        valid = []
        for tech in value:
            if not tech.strip():
                raise ValueError("Technologia nie może być pusta")
            valid.append(tech)
        if not valid:
            raise ValueError("Lista technologii musi zawierać co najmniej jeden element")
        return value
    