# Incident API

REST API подсистемы регистрации инцидентов информационной безопасности
(Контрольная работа №2, вариант 2).

## Стек
Python 3.12+, FastAPI, SQLAlchemy 2.x, Alembic, Pydantic 2, JWT (PyJWT), bcrypt, pytest + httpx.

## Быстрый запуск

Linux / macOS:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
alembic upgrade head
python -m app.scripts.seed
uvicorn app.main:app --reload
```

Windows (PowerShell):
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
copy .env.example .env
alembic upgrade head
python -m app.scripts.seed
uvicorn app.main:app --reload
```

Swagger UI: http://127.0.0.1:8000/docs

## Демо-пользователи (создаются seed-скриптом)
| Логин | Пароль | Роль |
|-------|--------|------|
| employee | employee123 | EMPLOYEE |
| analyst | analyst123 | ANALYST |

В Swagger: кнопка **Authorize** → ввести логин и пароль (поля `username`/`password`). Остальные поля формы оставить пустыми.

`POST /auth/register` всегда создаёт пользователя с ролью EMPLOYEE; аналитика создаёт только seed-скрипт.

## Тесты
```bash
pytest
```

## Эндпоинты
| Метод | URI | Описание | Роль |
|-------|-----|----------|------|
| POST | /auth/register | регистрация | — |
| POST | /auth/login | получение JWT | — |
| POST | /incidents | создать инцидент (статус NEW) | любая |
| GET | /incidents | список: фильтры `status`, `priority`, сортировка `sort_by`/`sort_order`, пагинация `limit`/`offset` | любая |
| GET | /incidents/{id} | инцидент по id | любая |
| PATCH | /incidents/{id} | изменить статус/приоритет (пишется история) | ANALYST |
| DELETE | /incidents/{id} | удалить | ANALYST |
| GET | /incidents/{id}/history | история изменения приоритета | любая |

Переходы статусов: `NEW → IN_PROGRESS → RESOLVED → CLOSED`, остальные дают `409`.

## Формат ошибок
Все ошибки (400, 401, 403, 404, 409, 500) возвращаются как `{"code": "...", "message": "..."}`.
Для ошибок валидации (`400 VALIDATION_ERROR`) добавляется список `details` с полями `field` и `message`.

Сортировка по `priority` и `status` идёт по логическому порядку (LOW → CRITICAL, NEW → CLOSED), а не по алфавиту.

## Конфигурация
Все настройки — в `.env` (шаблон `.env.example`). Перед использованием вне учебного стенда
смените `JWT_SECRET_KEY`.
