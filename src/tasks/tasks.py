from __future__ import annotations

from celery import shared_task

from tasks.services.digest import DeadlineDigestService


@shared_task(name="tasks.tasks.send_deadline_digest")
def send_deadline_digest() -> None:
    """
    Ежедневная задача: формирование и отправка дайджеста
    """
    DeadlineDigestService.send_digest()
