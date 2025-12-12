import datetime
import os
from unittest.mock import patch

import django
import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "app.settings")
django.setup()
User = get_user_model()


@pytest.fixture(autouse=True)
def mock_es_everywhere():
    with (
        patch("tasks.views.TaskSearchClient") as v,
        patch("tasks.signals.TaskSearchClient") as s,
    ):
        inst_v = v.return_value
        inst_s = s.return_value

        for inst in (inst_v, inst_s):
            inst.search.return_value = []
            inst.index.return_value = None
            inst.delete.return_value = None
            inst.ensure_index.return_value = None

        yield inst_v


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="tester",
        password="password123",
        email="tester@example.com",
    )


@pytest.fixture
def user2(db):
    return User.objects.create_user(
        username="executor",
        password="pass",
        email="executor@example.com",
    )


@pytest.fixture
def client():
    return APIClient()


@pytest.fixture
def auth_client(client, user):
    resp = client.post(
        "/auth/token/", {"username": user.username, "password": "password123"}
    )
    assert resp.status_code == 200, resp.content
    token = resp.data["token"]
    client.credentials(HTTP_AUTHORIZATION=f"Token {token}")
    return client


@pytest.fixture
def tomorrow_deadline():
    now = timezone.now()
    tomorrow_date = (now + datetime.timedelta(days=1)).date()

    tz = timezone.get_current_timezone()
    start = datetime.datetime.combine(tomorrow_date, datetime.time.min)
    start = timezone.make_aware(start, tz)
    return start
