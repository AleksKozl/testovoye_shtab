import logging
import sys

from django.apps import AppConfig
from django.core.management import call_command

logger = logging.getLogger(__name__)


class TasksConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "tasks"

    def ready(self):
        """Выполняется при запуске Django"""
        import tasks.signals  # noqa

        try:
            from tasks.es_client import TaskSearchClient

            client = TaskSearchClient()
            client.ensure_index()
            logger.info("Elasticsearch индекс проверен/создан при запуске")
        except Exception as e:
            logger.warning(f"Не удалось создать индекс Elasticsearch: {e}")

    def _is_development_server(self) -> bool:
        """
        Проверяет, на дебаг режим
        """
        from django.conf import settings

        if not settings.DEBUG:
            return False

        if len(sys.argv) > 1 and sys.argv[1] == "runserver":
            return True

        return False

    def _create_test_users(self) -> None:
        """
        Создает тестовых пользователей, вызывая команду create_test_users
        """
        try:
            call_command("create_test_users", verbosity=1)
            print("Тестовые пользователи созданы (если не существовали)")
        except Exception as e:
            print(f"Ошибка при создании тестовых пользователей: {e}")
