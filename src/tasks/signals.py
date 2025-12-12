import logging
from typing import Any

from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from tasks.es_client import TaskSearchClient
from tasks.models import Task

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Task)
def index_task(sender: type[Task], instance: Task, **kwargs: Any) -> None:
    logger.info(f"Сигнал индексации для задачи {instance.id}")
    client = TaskSearchClient()
    client.ensure_index()
    client.index_task(task_id=instance.id, title=instance.title)


@receiver(post_delete, sender=Task)
def delete_task_index(sender: type[Task], instance: Task, **kwargs: Any) -> None:
    logger.info(f"Сигнал удаления для задачи {instance.id}")
    client = TaskSearchClient()
    client.delete_task(task_id=instance.id)
