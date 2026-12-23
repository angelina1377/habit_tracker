#!/bin/bash
set -e

echo "Ожидание базы данных..."
until python -c "import psycopg2, os; psycopg2.connect(host=os.getenv('DB_HOST','db'), dbname=os.getenv('POSTGRES_DB'), user=os.getenv('POSTGRES_USER'), password=os.getenv('POSTGRES_PASSWORD'))" 2>/dev/null; do sleep 1; done


echo "Миграции..."
python manage.py migrate

echo "Сбор статики..."
python manage.py collectstatic --noinput

exec "$@"
