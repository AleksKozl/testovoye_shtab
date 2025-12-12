from django.utils.dateparse import parse_datetime
from rest_framework import status


def test_create_task_with_date_deadline(auth_client, user2):
    payload = {
        "title": "DateDeadline",
        "description": "<p>test</p>",
        "deadline": "2030-01-01",
        "priority": 5,
        "executors": [{"user": user2.id, "resolved": False}],
    }

    resp = auth_client.post("/tasks/create/", payload, format="json")
    assert resp.status_code == status.HTTP_201_CREATED, resp.data

    dt = parse_datetime(resp.data["deadline"])
    assert dt is not None, resp.data["deadline"]

    assert dt.time().hour == 23
    assert dt.time().minute == 59
    assert dt.time().second == 59
    assert dt.time().microsecond == 999999


def test_create_task_with_datetime_deadline(auth_client, user2):
    payload = {
        "title": "DatetimeDeadline",
        "description": "<p>test</p>",
        "deadline": "2030-01-01T12:00",
        "priority": 2,
        "executors": [{"user": user2.id, "resolved": False}],
    }

    resp = auth_client.post("/tasks/create/", payload, format="json")
    assert resp.status_code == status.HTTP_201_CREATED, resp.data

    dt = parse_datetime(resp.data["deadline"])
    assert dt is not None, resp.data["deadline"]
    assert dt.time().hour == 12
    assert dt.time().minute == 0
