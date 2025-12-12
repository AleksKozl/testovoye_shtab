from __future__ import annotations

from datetime import UTC, datetime, time
from typing import Any

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import serializers

from tasks.models import Task, TaskExecutor

User = get_user_model()


class TaskExecutorSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
    )

    class Meta:
        model = TaskExecutor
        fields = ["id", "user", "resolved"]
        read_only_fields = ["id"]


class TaskSerializer(serializers.ModelSerializer):
    executors = TaskExecutorSerializer(many=True, required=False)
    is_resolved = serializers.BooleanField(read_only=True)

    class Meta:
        model = Task
        fields = [
            "id",
            "title",
            "description",
            "deadline",
            "priority",
            "executors",
            "is_resolved",
        ]
        read_only_fields = ["id", "is_resolved"]

    def validate_priority(self, value):
        return min(3, max(1, int(value)))

    def validate_deadline(self, value):
        raw = self.initial_data.get("deadline")
        if isinstance(raw, str) and "T" not in raw:
            value = datetime.combine(value.date(), time.max)

        if timezone.is_naive(value):
            value = timezone.make_aware(value, UTC)
        else:
            value = value.astimezone(UTC)

        return value

    def create(self, validated_data: dict[str, Any]) -> Task:
        executors_data = validated_data.pop("executors", [])
        owner = validated_data.pop("owner", None)

        task = Task.objects.create(owner=owner, **validated_data)

        for item in executors_data:
            TaskExecutor.objects.create(
                task=task,
                user=item["user"],
                resolved=item.get("resolved", False),
            )

        return task

    def update(self, instance: Task, validated_data: dict[str, Any]) -> Task:
        executors_data = validated_data.pop("executors", None)

        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()

        if executors_data is None:
            return instance

        existing = {ex.user_id: ex for ex in instance.executors.all()}
        new_user_ids = set()

        for item in executors_data:
            user = item["user"]
            resolved = item.get("resolved", False)
            new_user_ids.add(user.id)

            if user.id in existing:
                executor = existing[user.id]
                previously_resolved = executor.resolved

                executor.resolved = resolved
                if resolved and not previously_resolved:
                    executor.mark_resolved()
                else:
                    executor.save(update_fields=["resolved"])

            else:
                TaskExecutor.objects.create(
                    task=instance,
                    user=user,
                    resolved=resolved,
                )

        for user_id, executor in existing.items():
            if user_id not in new_user_ids:
                executor.delete()

        return instance
