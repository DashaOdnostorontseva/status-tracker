#!/usr/bin/env bash
set -e

echo "[entrypoint] Выполняю миграции базы данных..."
alembic upgrade head

echo "[entrypoint] Запускаю Uvicorn..."
exec uvicorn src.main:app \
    --host 0.0.0.0 \
    --port "${PORT:-8000}" \
    --workers "${WEB_CONCURRENCY:-1}"
