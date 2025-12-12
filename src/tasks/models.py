from __future__ import annotations

from django.contrib.auth import get_user_model
from django.db import models
from django.utils import timezone

User = get_user_model()


class Task(models.Model):
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="tasks",
    )

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    deadline = models.DateTimeField()
    priority = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_resolved(self) -> bool:
        return not self.executors.filter(resolved=False).exists()

    def __str__(self):
        return self.title


class TaskExecutor(models.Model):
    task = models.ForeignKey(
        Task,
        related_name="executors",
        on_delete=models.CASCADE,
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    resolved = models.BooleanField(default=False)
    resolved_at = models.DateTimeField(null=True, blank=True)

    def mark_resolved(self):
        if not self.resolved:
            self.resolved = True
            self.resolved_at = timezone.now()
            self.save(update_fields=["resolved", "resolved_at"])

    def __str__(self):
        return f"{self.user} → {self.task}"
