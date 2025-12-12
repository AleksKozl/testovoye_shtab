import datetime
from unittest.mock import patch
from django.utils import timezone

from tasks.models import Task, TaskExecutor
from tasks.services.digest import DeadlineDigestService


def test_digest_collects_only_tomorrow_tasks(user, user2, tomorrow_deadline):
    with patch('tasks.signals.index_task'):
        t = Task.objects.create(
            owner=user,
            title="Tomorrow task",
            description="",
            deadline=tomorrow_deadline,
            priority=1,
        )
        TaskExecutor.objects.create(task=t, user=user2, resolved=False)

        nextweek = timezone.now() + datetime.timedelta(days=7)
        t2 = Task.objects.create(
            owner=user,
            title="Next week",
            description="",
            deadline=nextweek,
            priority=1,
        )
        TaskExecutor.objects.create(task=t2, user=user2, resolved=False)

        messages = list(DeadlineDigestService.collect_messages())
        assert len(messages) == 1
        assert "Tomorrow task" in messages[0].body
