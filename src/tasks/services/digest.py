from __future__ import annotations

import datetime
import logging
from collections import defaultdict
from collections.abc import Iterable

from django.contrib.auth import get_user_model
from django.utils import timezone

from common.email import EmailMessage, EmailSenderMock
from tasks.models import TaskExecutor

User = get_user_model()
logger = logging.getLogger(__name__)


class DeadlineDigestService:
    """
    Формирование и отправка дайджеста по задачам,
    deadline которых наступит завтра
    """

    @staticmethod
    def collect_messages() -> Iterable[EmailMessage]:
        now = timezone.now()
        tomorrow = (now + datetime.timedelta(days=1)).date()

        logger.info(f"Сбор дайджеста на дату: {tomorrow}")

        tz = timezone.get_current_timezone()

        start = datetime.datetime.combine(tomorrow, datetime.time.min)
        end = datetime.datetime.combine(tomorrow, datetime.time.max)

        start = timezone.make_aware(start, tz)
        end = timezone.make_aware(end, tz)

        logger.info(f"Диапазон времени: {start} - {end}")

        executors = TaskExecutor.objects.select_related("user", "task").filter(
            resolved=False, task__deadline__range=(start, end)
        )

        logger.info(f"Найдено исполнителей с задачами на завтра: {executors.count()}")

        tasks_by_user = defaultdict(list)
        user_ids = set()

        for ex in executors:
            tasks_by_user[ex.user_id].append(ex.task)
            user_ids.add(ex.user_id)
            logger.info(f"Задача для пользователя {ex.user_id}: {ex.task.title}")

        if not user_ids:
            logger.info("Нет задач на завтра для дайджеста")
            return []

        users = {u.id: u for u in User.objects.filter(id__in=user_ids)}

        messages: list[EmailMessage] = []

        for user_id, tasks_list in tasks_by_user.items():
            user = users.get(user_id)
            if not user:
                continue
            if not user.email:
                continue

            subject = "Task Deadline Reminder"

            body_lines = [
                "Здравствуйте!",
                "У этих задач завтра наступает дедлайн:",
                "",
            ]
            for t in tasks_list:
                body_lines.append(f"- {t.title} (deadline: {t.deadline})")

            body = "\n".join(body_lines)

            logger.info(
                f"Формирование письма для {user.email} с {len(tasks_list)} задачами"
            )

            messages.append(
                EmailMessage(
                    to=user.email,
                    subject=subject,
                    body=body,
                )
            )

        return messages

    @staticmethod
    def send_digest() -> None:
        logger.info("Запуск отправки дайджеста")
        messages = list(DeadlineDigestService.collect_messages())
        logger.info(f"Всего писем для отправки: {len(messages)}")
        if messages:
            EmailSenderMock.send_bulk(messages)
            logger.info("Дайджест отправлен успешно")
        else:
            logger.info("Нет писем для отправки")
