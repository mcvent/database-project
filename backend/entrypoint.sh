#!/usr/bin/env bash
set -e

echo "Применение миграций базы данных..."
alembic upgrade head

echo "Запуск сервера FastAPI..."
if [ "${DEBUG}" = "true" ]; then
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
else
    exec uvicorn app.main:app --host 0.0.0.0 --port 8000
fi
