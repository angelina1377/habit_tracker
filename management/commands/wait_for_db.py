# wait_for_db.py
import time
from django.db import connection
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    def handle(self, *args, **options):
        self.stdout.write("Ожидание Postgres...")
        db_up = False
        while not db_up:
            try:
                connection.ensure_connection()
                db_up = True
            except Exception:
                self.stdout.write("База недоступна, ждём...")
                time.sleep(1)
        self.stdout.write(self.style.SUCCESS("База доступна!"))
