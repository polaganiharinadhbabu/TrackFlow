
# Test customer notifications
def test_customer_notifications(client, customer_headers):

    response = client.get(
        "/api/notifications/",
        headers=customer_headers
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


# Test partner notifications
def test_partner_notifications(client, partner_headers):

    response = client.get(
        "/api/notifications/",
        headers=partner_headers
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


# Test unread notification count
def test_unread_count(client, customer_headers):

    response = client.get(
        "/api/notifications/unread-count",
        headers=customer_headers
    )

    assert response.status_code == 200
    assert response.json()["unread_count"] >= 0


# Test notification pagination
def test_notification_limit(client, customer_headers):

    response = client.get(
        "/api/notifications/?limit=1",
        headers=customer_headers
    )

    assert response.status_code == 200
    assert len(response.json()) <= 1


# Test notifications without authentication
def test_notifications_without_token(client):

    response = client.get("/api/notifications/")

    assert response.status_code == 401


# Test invalid pagination
def test_invalid_notification_limit(
    client,
    customer_headers
):

    response = client.get(
        "/api/notifications/?limit=0",
        headers=customer_headers
    )

    assert response.status_code == 422


# Test nonexistent notification
def test_notification_not_found(
    client,
    customer_headers
):

    response = client.patch(
        "/api/notifications/999999999/read",
        headers=customer_headers
    )

    assert response.status_code == 404


# Test notification ownership security
def test_notification_ownership(
    client,
    partner_headers
):

    response = client.patch(
        "/api/notifications/13/read",
        headers=partner_headers
    )

    assert response.status_code == 404


# Test unauthorized notification deletion
def test_unauthorized_notification_delete(
    client,
    partner_headers
):

    response = client.delete(
        "/api/notifications/13",
        headers=partner_headers
    )

    assert response.status_code == 404


# Test notification data structure
def test_notification_structure(
    client,
    customer_headers
):

    response = client.get(
        "/api/notifications/",
        headers=customer_headers
    )

    assert response.status_code == 200

    notifications = response.json()

    assert len(notifications) > 0

    for notification in notifications:

        assert "id" in notification
        assert "user_id" in notification
        assert "title" in notification
        assert "message" in notification
        assert "is_read" in notification
        assert "created_at" in notification
