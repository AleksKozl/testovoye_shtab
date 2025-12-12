def test_ip_middleware_updates_profile(auth_client, user, client):
    client.credentials(
        HTTP_AUTHORIZATION=auth_client._credentials["HTTP_AUTHORIZATION"]
    )
    client.get("/tasks/")

    user.refresh_from_db()
    assert user.profile.last_ip != ""
