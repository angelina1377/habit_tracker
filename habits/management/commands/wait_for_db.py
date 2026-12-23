import time

from django.core.management.base import BaseCommand
from django.db import connections
from django.db.utils import OperationalError


class Command(BaseCommand):
    help = 'Ждёт, пока база данных станет доступна'

    def handle(self, *args, **options):
        self.stdout.write('Ожидание базы данных...')
        for i in range(30):
            try:
                connections['default'].ensure_connection()
                self.stdout.write(self.style.SUCCESS('База данных доступна!'))
                return
            except OperationalError:
                self.stdout.write(f'База не готова, попытка {i + 1}/30...')
                time.sleep(1)
        self.stdout.write(self.style.ERROR('База так и не стала доступна'))
        raise OperationalError('Не удалось подключиться к базе данных')
