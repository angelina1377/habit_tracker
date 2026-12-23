# Habit Tracker

Трекер привычек на Django. Напоминания о привычках отправляются
автоматически по расписанию (Celery + Redis).

## Стек
- Python 3.11, Django 6.0
- PostgreSQL (в Docker), Redis
- Celery + Redis, django-celery-beat, django-celery-results
- DRF, JWT
- Nginx, Docker Compose
- CI/CD: GitHub Actions (тесты, линтинг, сборка образа, автодеплой)

## Запуск проекта локально (без Docker)

1. Создать виртуальное окружение и установить зависимости:

       python -m venv .venv
       source .venv/bin/activate
       pip install -r requirements.txt

2. Создать файл `.env` по образцу `.env.example`, заполнив SECRET_KEY,
   данные базы и токен Telegram-бота. Для локального запуска в нём
   должно быть `DB_HOST=localhost`.

3. Запустить PostgreSQL и применить миграции:

       python manage.py migrate

4. Запустить Redis (если не запущен):

       redis-server --daemonize yes

5. Запустить сервер Django:

       python manage.py runserver

6. В отдельном терминале запустить Celery:

       celery -A config worker -B -l info

Сервер доступен на http://127.0.0.1:8000/
Напоминания проверяются планировщиком каждый час.

## Запуск проекта через Docker Compose (одной командой)

1. Склонируйте репозиторий и перейдите в папку проекта.
2. Создайте файл `.env` по образцу `.env.example`, заполнив SECRET_KEY
   и данные базы.
3. Запустите все сервисы одной командой:

       docker compose up -d --build

   Поднимутся: PostgreSQL, Redis, Django-приложение (gunicorn),
   Celery worker, Celery beat и Nginx.
   Миграции и сбор статики выполняются автоматически (entrypoint.sh).
4. Приложение: http://127.0.0.1 (документация — /swagger/)
5. Остановить: `docker compose down`
6. Остановить вместе с данными базы: `docker compose down -v`

### Состав сервисов

| Сервис      | Назначение                              |
|-------------|-----------------------------------------|
| web         | Django + gunicorn (порт 8000 за Nginx)  |
| db          | PostgreSQL 15                           |
| redis       | Брокер и бэкенд Celery                  |
| celery      | Celery worker (отправка напоминаний)    |
| celery_beat | Celery beat (расписание напоминаний)    |
| nginx       | Реверс-прокси, статика и медиа          |

## CI/CD (GitHub Actions)

Workflow `.github/workflows/deploy.yml` запускается на каждый push
в ветки `hw_docker_compose` и `develop` и на PR в `develop`.

Этапы pipeline:

1. **test** — линтинг flake8, применение миграций и запуск тестов
   (pytest) с тестовой базой PostgreSQL в сервис-контейнере.
2. **build** — проверка, что Docker-образ проекта собирается.
3. **deploy** — при успешных проверках автоматический деплой на сервер
   по SSH: получение кода ветки, `docker compose up -d --build`.

## Настройка деплоя на сервер

1. Сервер (Yandex Cloud VM) с установленными Docker и Docker Compose.
2. SSH-доступ для деплоя: отдельный ключ, публичная часть добавлена
   в `~/.ssh/authorized_keys` на сервере.
3. В секретах репозитория (Settings → Secrets and variables → Actions)
   настроены:
   - `SERVER_HOST` — публичный IP сервера;
   - `SERVER_USER` — пользователь SSH;
   - `SERVER_SSH_KEY` — приватный ключ целиком.
4. На сервере в `~/habit_tracker` склонирован репозиторий и создан
   файл `.env` (с реальными паролями и `ALLOWED_HOSTS` с IP сервера).
5. Порт 80 открыт в правилах безопасности облака.
