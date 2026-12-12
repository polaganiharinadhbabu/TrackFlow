
# Test customer assignment list
def test_customer_assignments(client, customer_headers):

    response = client.get(
        "/api/assignments/",
        headers=customer_headers
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


# Test partner assignment list
def test_partner_assignments(client, partner_headers):

    response = client.get(
        "/api/assignments/",
        headers=partner_headers
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


# Test assignment details
def test_assignment_details(client, partner_headers):

    response = client.get(
        "/api/assignments/1",
        headers=partner_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == 1
    assert "order_id" in data
    assert "partner_id" in data
    assert "status" in data


# Test nonexistent assignment
def test_assignment_not_found(client, partner_headers):

    response = client.get(
        "/api/assignments/999999999",
        headers=partner_headers
    )

    assert response.status_code == 404


# Test assignments without authentication
def test_assignments_without_token(client):

    response = client.get("/api/assignments/")

    assert response.status_code == 401


# Test customer creating assignment
def test_customer_create_assignment(
    client,
    customer_headers
):

    response = client.post(
        "/api/assignments/",
        headers=customer_headers,
        json={
            "order_id": 2,
            "partner_id": 1
        }
    )

    assert response.status_code == 403


# Test partner creating assignment
def test_partner_create_assignment(
    client,
    partner_headers
):

    response = client.post(
        "/api/assignments/",
        headers=partner_headers,
        json={
            "order_id": 2,
            "partner_id": 1
        }
    )

    assert response.status_code == 403


# Test customer updating delivery status
def test_customer_update_status(
    client,
    customer_headers
):

    response = client.patch(
        "/api/assignments/1/status",
        headers=customer_headers,
        json={
            "status": "picked_up"
        }
    )

    assert response.status_code == 403


# Test invalid delivery status
def test_invalid_delivery_status(
    client,
    partner_headers
):

    response = client.patch(
        "/api/assignments/1/status",
        headers=partner_headers,
        json={
            "status": "invalid_status"
        }
    )

    assert response.status_code == 422


# Test invalid transition on completed delivery
def test_completed_delivery_transition(
    client,
    partner_headers
):

    response = client.patch(
        "/api/assignments/1/status",
        headers=partner_headers,
        json={
            "status": "picked_up"
        }
    )

    assert response.status_code == 409
