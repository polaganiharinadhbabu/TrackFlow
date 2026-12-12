
# Test customer latest GPS location
def test_customer_latest_location(
    client,
    customer_headers
):

    response = client.get(
        "/api/tracking/2/latest",
        headers=customer_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["order_id"] == 2
    assert "latitude" in data
    assert "longitude" in data
    assert "timestamp" in data
    assert -90 <= data["latitude"] <= 90
    assert -180 <= data["longitude"] <= 180


# Test partner latest GPS location
def test_partner_latest_location(
    client,
    partner_headers
):

    response = client.get(
        "/api/tracking/2/latest",
        headers=partner_headers
    )

    assert response.status_code == 200
    assert response.json()["order_id"] == 2


# Test tracking history
def test_tracking_history(
    client,
    customer_headers
):

    response = client.get(
        "/api/tracking/2/history",
        headers=customer_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) > 0

    for location in data:
        assert location["order_id"] == 2


# Test tracking history limit
def test_tracking_history_limit(
    client,
    customer_headers
):

    response = client.get(
        "/api/tracking/2/history?limit=1",
        headers=customer_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


# Test tracking without authentication
def test_tracking_without_token(client):

    response = client.get(
        "/api/tracking/2/latest"
    )

    assert response.status_code == 401


# Test nonexistent order
def test_tracking_order_not_found(
    client,
    customer_headers
):

    response = client.get(
        "/api/tracking/999999999/latest",
        headers=customer_headers
    )

    assert response.status_code == 404


# Test customer updating GPS location
def test_customer_update_location(
    client,
    customer_headers
):

    response = client.post(
        "/api/tracking/location",
        headers=customer_headers,
        json={
            "order_id": 2,
            "latitude": 16.5062,
            "longitude": 80.6480,
            "speed": 35,
            "accuracy": 5
        }
    )

    assert response.status_code == 403


# Test invalid latitude
def test_invalid_latitude(
    client,
    partner_headers
):

    response = client.post(
        "/api/tracking/location",
        headers=partner_headers,
        json={
            "order_id": 2,
            "latitude": 100,
            "longitude": 80.6480,
            "speed": 35,
            "accuracy": 5
        }
    )

    assert response.status_code == 422


# Test invalid longitude
def test_invalid_longitude(
    client,
    partner_headers
):

    response = client.post(
        "/api/tracking/location",
        headers=partner_headers,
        json={
            "order_id": 2,
            "latitude": 16.5062,
            "longitude": 200,
            "speed": 35,
            "accuracy": 5
        }
    )

    assert response.status_code == 422


# Test GPS tracking for completed delivery
def test_delivered_order_tracking(
    client,
    partner_headers
):

    response = client.post(
        "/api/tracking/location",
        headers=partner_headers,
        json={
            "order_id": 1,
            "latitude": 16.5062,
            "longitude": 80.6480,
            "speed": 35,
            "accuracy": 5
        }
    )

    assert response.status_code == 409
