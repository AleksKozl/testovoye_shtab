def test_token_obtain(client, user):
    resp = client.post(
        "/auth/token/",
        {
            "username": "tester",
            "password": "password123",
        },
    )
    assert resp.status_code == 200
    assert "token" in resp.data
