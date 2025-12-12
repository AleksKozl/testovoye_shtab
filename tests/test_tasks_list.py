import datetime

from django.utils import timezone


def test_list_filters_by_deadline(auth_client, user2):
    tomorrow = timezone.now().date() + datetime.timedelta(days=1)

    auth_client.post(
        "/tasks/create/",
        {
            "title": "Tomorrow",
            "description": "",
            "deadline": str(tomorrow),
            "priority": 1,
            "executors": [{"user": user2.id}],
        },
        format="json",
    )

    week = timezone.now().date() + datetime.timedelta(days=7)
    auth_client.post(
        "/tasks/create/",
        {
            "title": "Next week",
            "description": "",
            "deadline": str(week),
            "priority": 1,
            "executors": [{"user": user2.id}],
        },
        format="json",
    )

    resp = auth_client.get(f"/tasks/?deadline={tomorrow}")
    assert resp.status_code == 200
    assert len(resp.data) == 1
    assert resp.data[0]["title"] == "Tomorrow"


def test_list_search_uses_es(monkeypatch, auth_client, user2):
    req_1 = auth_client.post(
        "/tasks/create/",
        {
            "title": "Hello",
            "description": "",
            "deadline": "2030-01-01",
            "priority": 1,
            "executors": [{"user": user2.id}],
        },
        format="json",
    )

    _ = auth_client.post(
        "/tasks/create/",
        {
            "title": "World",
            "description": "",
            "deadline": "2030-01-01",
            "priority": 1,
            "executors": [{"user": user2.id}],
        },
        format="json",
    )

    class MockES:
        def search(self, q):
            return [req_1.data["id"]]

    monkeypatch.setattr("tasks.views.TaskSearchClient", lambda: MockES())

    resp = auth_client.get("/tasks/?search=Hello")
    assert resp.status_code == 200
    assert len(resp.data) == 1
    assert resp.data[0]["id"] == req_1.data["id"]
