# Habit Tracker

Трекер привычек на Django. Напоминания о привычках отправляются
автоматически по расписанию (Celery + Redis).

## Стек
- Python 3.14, Django 6.0
- SQLite
- Celery + Redis, django-celery-beat, django-celery-results
- DRF, JWT

## Запуск проекта

1. Создать виртуальное окружение и установить зависимости:

   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt

2. Применить миграции:

   python manage.py migrate

3. Запустить Redis (если не запущен):

   redis-server --daemonize yes

4. Запустить сервер Django:

   python manage.py runserver

5. В отдельном терминале запустить Celery:

   celery -A config worker -B -l info

Сервер доступен на http://127.0.0.1:8000/
Напоминания проверяются планировщиком каждый час.
## Запуск проекта через Docker Compose

1. Склонируйте репозиторий и перейдите в папку проекта.
2. Создайте файл .env по образцу .env.example, заполнив SECRET_KEY
   и данные базы.
3. Запустите все сервисы одной командой:
   docker-compose up -d --build
   Поднимутся: PostgreSQL, Redis, Django-приложение,
   Celery worker и Celery beat.
4. Приложение: http://127.0.0.1:8000 (документация — /swagger/)
5. Остановить: docker-compose down
6. Остановить вместе с данными базы: docker-compose down -v
