#!/bin/bash
set -e

echo "Ожидание базы данных..."
python manage.py wait_for_db

echo "Миграции..."
python manage.py migrate

echo "Сбор статики..."
python manage.py collectstatic --noinput

exec "$@"
