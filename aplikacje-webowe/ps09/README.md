# Portfolio projektów Data Science - FastAPI (Zadanie 8)

Rozbudowana wersja aplikacji z poprzedniego zadania. Zamiast trzymać dane w pamięci w słowniku, aplikacja korzysta z bazy danych (SQLite) przez SQLAlchemy w trybie asynchronicznym. Dodano też walidację danych w Pydantic, obsługę błędów oraz testy w pytest.

## Wymagania i instalacja

Do uruchomienia potrzebny jest Python (najlepiej 3.11 lub nowszy).

1. Tworzymy i aktywujemy środowisko wirtualne:
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate
```

2. Instalujemy potrzebne biblioteki z pliku `requirements.txt`:
```bash
pip install -r requirements.txt
```

## Konfiguracja bazy danych

Domyślnie aplikacja tworzy lokalny plik bazy SQLite o nazwie `data.db` w głównym folderze projektu. Nie trzeba nic ręcznie konfigurować, tabele oraz przykładowe 3 projekty utworzą się same przy pierwszym uruchomieniu.

## Uruchomienie aplikacji

Serwer odpalamy poleceniem:
```bash
uvicorn main:app --reload
```

Po uruchomieniu API działa pod adresem `http://127.0.0.1:8000`.
Dokumentacja endpointów (gdzie można wszystko wyklikać):
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Uruchomienie testów

Testy znajdują się w folderze `tests/` i działają na tymczasowej bazie w pamięci (nie psują danych w `data.db`). Żeby je uruchomić, wpisujemy:
```bash
pytest -v
```

## Struktura projektu

- `main.py` - główny plik aplikacji
- `database.py` - połączenie z bazą danych
- `models.py` - modele tabel SQLAlchemy
- `schemas.py` - modele Pydantic i walidatory danych
- `services.py` - operacje na bazie danych
- `exceptions.py` - wyjątki i obsługa kodów błędów HTTP
- `routers/projects.py` - wszystkie endpointy `/api/...`
- `tests/` - testy jednostkowe walidatorów oraz testy integracyjne endpointów
