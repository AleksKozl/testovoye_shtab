from django.core.management.base import BaseCommand
from tasks.es_client import TaskSearchClient
from tasks.models import Task


class Command(BaseCommand):
    help = 'Переиндексирует все задачи в Elasticsearch'

    def handle(self, *args, **options):
        client = TaskSearchClient()

        try:
            client.es.indices.delete(index=client.index_name, ignore_unavailable=True)
            self.stdout.write(self.style.SUCCESS(f"Индекс {client.index_name} удален"))
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"Ошибка при удалении индекса: {e}"))

        client.ensure_index()
        self.stdout.write(self.style.SUCCESS(f"Индекс {client.index_name} создан"))

        tasks = Task.objects.all()
        count = tasks.count()

        for i, task in enumerate(tasks, 1):
            client.index_task(task.id, task.title)
            self.stdout.write(f"Индексирована задача {i}/{count}: {task.title} (ID: {task.id})")

        self.stdout.write(self.style.SUCCESS(f"Успешно переиндексировано {count} задач"))
