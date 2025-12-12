from __future__ import annotations

import datetime
from typing import Any

from django.db.models import QuerySet
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_datetime
from rest_framework import generics, permissions, status
from rest_framework.authentication import TokenAuthentication
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from tasks.es_client import TaskSearchClient
from tasks.models import Task, TaskExecutor
from tasks.serializers import TaskExecutorSerializer, TaskSerializer

dt_timezone = timezone.get_default_timezone()


def parse_deadline_param(value):
    if "T" in value or ":" in value:
        dt = parse_datetime(value)
        if dt and timezone.is_naive(dt):
            dt = timezone.make_aware(dt, timezone=dt_timezone)
        return dt, dt

    d = parse_date(value)
    if d:
        start = datetime.datetime(d.year, d.month, d.day, 0, 0, 0, tzinfo=dt_timezone)
        end = datetime.datetime(
            d.year, d.month, d.day, 23, 59, 59, 999999, tzinfo=dt_timezone
        )
        return start, end

    return None


class TaskCreateAPIView(generics.CreateAPIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    serializer_class = TaskSerializer

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class TaskDeleteAPIView(generics.DestroyAPIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    serializer_class = TaskSerializer

    def get_queryset(self):
        return Task.objects.filter(owner=self.request.user)


class TaskUpdateAPIView(generics.UpdateAPIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    serializer_class = TaskSerializer

    def get_queryset(self):
        return Task.objects.filter(owner=self.request.user)


class TaskListAPIView(generics.ListAPIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    serializer_class = TaskSerializer

    def get_queryset(self) -> QuerySet[Task]:
        qs = (
            Task.objects.filter(owner=self.request.user)
            .select_related("owner")
            .prefetch_related("executors__user")
        )

        search_query = self.request.query_params.get("search")
        if search_query:
            client = TaskSearchClient()
            task_ids = client.search(search_query)
            if not task_ids:
                return qs.none()
            qs = qs.filter(id__in=task_ids)

        deadline_param = self.request.query_params.get("deadline")
        if deadline_param:
            interval = parse_deadline_param(deadline_param)
            if interval:
                start, end = interval
                print("PARSED DEADLINE:", start, end, flush=True)
                qs = qs.filter(deadline__range=(start, end))

        return qs

    def list(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        queryset = self.get_queryset()

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class TaskExecutorResolveAPIView(APIView):
    authentication_classes = [TokenAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request: Request, pk: int, *args: Any, **kwargs: Any) -> Response:
        try:
            executor = TaskExecutor.objects.select_related("user", "task").get(
                task_id=pk, user=request.user
            )
        except TaskExecutor.DoesNotExist:
            return Response(
                {"detail": "You are not an executor of this task."},
                status=status.HTTP_403_FORBIDDEN,
            )

        if not executor.resolved:
            executor.mark_resolved()

        serializer = TaskExecutorSerializer(executor)
        return Response(serializer.data, status=status.HTTP_200_OK)
