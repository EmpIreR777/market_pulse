#!/bin/sh
set -e

cd /backend

echo "⏳ Выполняется миграция базы данных..."
PYTHONPATH=/backend python -m src.run_migrations

echo "✅ Миграция успешно завершена!"

echo "🌱 Загрузка тестовых данных (seed)..."
PYTHONPATH=/backend python /backend/scripts/apply_seed.py
echo "✅ Сид загружен!"

echo "🚀 Запуск приложения..."
exec "$@"
