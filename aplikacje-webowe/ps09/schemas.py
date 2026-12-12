from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, TypeAdapter, field_validator
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from exceptions import DuplicateProjectException
from models import ProjectDB


class ProjectBase(BaseModel):
    name: str = Field(min_length=1, max_length=200, examples=["Predykcja odejść klientów"])
    description: str = Field(min_length=1, max_length=2000, examples=["Model XGBoost do analizy churnu."])
    technologies: list[str] = Field(min_length=1, examples=[["Python", "Pandas", "XGBoost"]])
    problem_statement: str = Field(
        min_length=1,
        max_length=1000,
        examples=["Ograniczenie strat wynikających z nadmiernych zapasów oraz braków towaru na półkach."],
    )
    repository_url: str | None = Field(default=None, examples=["https://github.com/example/demand-forecasting"])
    rating: int = Field(ge=1, le=5, examples=[5])

    @field_validator("name", "description", "problem_statement")
    @classmethod
    def validate_not_empty(cls, value: str) -> str:
        clean = value.strip()
        if not clean:
            raise ValueError("Pole nie może być puste")
        return clean

    @field_validator("rating")
    @classmethod
    def validate_rating(cls, value: int) -> int:
        if not 1 <= value <= 5:
            raise ValueError("Ocena musi być liczbą z zakresu od 1 do 5")
        return value

    @field_validator("technologies")
    @classmethod
    def validate_technologies(cls, value: list[str]) -> list[str]:
        valid: list[str] = []
        seen_lower: set[str] = set()
        for tech in value:
            clean = tech.strip()
            if not clean:
                raise ValueError("Technologia nie może być pusta")
            if clean.lower() not in seen_lower:
                seen_lower.add(clean.lower())
                valid.append(clean)

        if len(valid) < 1:
            raise ValueError("Lista technologii musi zawierać co najmniej jedną technologię")
        if len(valid) > 10:
            raise ValueError("Lista technologii nie może zawierać więcej niż 10 technologii")
        return valid

    @field_validator("repository_url")
    @classmethod
    def validate_repository_url(cls, value: str | None) -> str | None:
        if value is None:
            return None
        clean = value.strip()
        if not clean:
            return None
        try:
            validated = TypeAdapter(HttpUrl).validate_python(clean)
        except Exception as exc:
            raise ValueError("Podany adres repository_url nie jest prawidłowym adresem URL") from exc
        return str(validated)

    async def validate_unique_name(self, db: AsyncSession, exclude_project_id: int | None = None) -> None:
        """Walidator bazodanowy sprawdzający unikalność nazwy projektu."""
        stmt = select(ProjectDB).where(func.lower(ProjectDB.name) == self.name.lower())
        if exclude_project_id is not None:
            stmt = stmt.where(ProjectDB.id != exclude_project_id)
        result = await db.execute(stmt)
        if result.scalar_one_or_none() is not None:
            raise DuplicateProjectException(self.name)


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(ProjectBase):
    pass


class ProjectResponse(ProjectBase):
    id: int
    added_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @field_validator("technologies", mode="before")
    @classmethod
    def extract_technology_names(cls, value):
        if isinstance(value, list):
            return [item.name if hasattr(item, "name") else item for item in value]
        return value