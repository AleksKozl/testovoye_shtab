from django.urls import path

from tasks.views import (
    TaskCreateAPIView,
    TaskDeleteAPIView,
    TaskExecutorResolveAPIView,
    TaskListAPIView,
    TaskUpdateAPIView,
)

urlpatterns = [
    path("", TaskListAPIView.as_view(), name="task-list"),
    path("create/", TaskCreateAPIView.as_view(), name="task-create"),
    path("<int:pk>/delete/", TaskDeleteAPIView.as_view(), name="task-delete"),
    path("<int:pk>/update/", TaskUpdateAPIView.as_view(), name="task-update"),
    path(
        "<int:pk>/executors/me/resolve/",
        TaskExecutorResolveAPIView.as_view(),
        name="task-executor-resolve",
    ),
]
