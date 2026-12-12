import logging
from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("portfolio_api")


class ProjectNotFoundException(Exception):
    def __init__(self, project_id: int):
        self.project_id = project_id
        super().__init__(f"Projekt o ID {project_id} nie został znaleziony")


class DuplicateProjectException(Exception):
    def __init__(self, name: str):
        self.name = name
        super().__init__(f"Projekt o nazwie '{name}' już istnieje")


async def project_not_found_handler(request: Request, excep: ProjectNotFoundException):
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": f"Projekt o ID {excep.project_id} nie został znaleziony"})


async def duplicate_project_handler(request: Request, excep: DuplicateProjectException):
    return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"detail": f"Projekt o nazwie '{excep.name}' już istnieje"})


async def validation_exception_handler(request: Request, excep: RequestValidationError):
    logger.warning(f"Błąd walidacji żądania {request.url.path}: {excep.errors()}")
    return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, content={"detail": excep.errors()})


async def sqlalchemy_exception_handler(
    request: Request, excep: SQLAlchemyError):
    if isinstance(excep, IntegrityError):
        logger.warning(f"Konflikt integralności bazy danych: {excep}")
        return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"detail": "Konflikt danych w bazie (naruszenie unikalności)"})

    logger.exception(f"Błąd bazy danych podczas obsługi {request.url.path}")
    return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"detail": "Wystąpił wewnętrzny błąd bazy danych"})


async def unhandled_exception_handler(request: Request, excep: Exception):
    logger.exception(f"Nieoczekiwany błąd serwera dla {request.url.path}")
    return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"detail": "Wystąpił nieoczekiwany błąd serwera"})


