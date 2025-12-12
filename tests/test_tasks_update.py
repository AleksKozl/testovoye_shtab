def test_update_replaces_executors(auth_client, user2):
    create = auth_client.post(
        "/tasks/create/",
        {
            "title": "T1",
            "description": "",
            "deadline": "2030-01-01",
            "priority": 1,
            "executors": [{"user": user2.id}],
        },
        format="json",
    )
    task_id = create.data["id"]

    resp = auth_client.put(
        f"/tasks/{task_id}/update/",
        {
            "title": "T1 changed",
            "description": "",
            "deadline": "2030-01-01",
            "priority": 1,
            "executors": [],
        },
        format="json",
    )

    assert resp.status_code == 200
    assert resp.data["executors"] == []
