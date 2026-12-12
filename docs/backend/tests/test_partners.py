
# Test partner profile
def test_partner_profile(client, partner_headers):

    response = client.get(
        "/api/partners/me",
        headers=partner_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert "id" in data
    assert "user_id" in data
    assert "vehicle_type" in data
    assert "vehicle_number" in data
    assert "is_available" in data


# Test profile without authentication
def test_partner_without_token(client):

    response = client.get(
        "/api/partners/me"
    )

    assert response.status_code == 401


# Test customer accessing partner profile
def test_customer_partner_profile(
    client,
    customer_headers
):

    response = client.get(
        "/api/partners/me",
        headers=customer_headers
    )

    assert response.status_code == 403


# Test customer accessing all partners
def test_customer_list_partners(
    client,
    customer_headers
):

    response = client.get(
        "/api/partners/",
        headers=customer_headers
    )

    assert response.status_code == 403


# Test partner accessing admin partner list
def test_partner_list_partners(
    client,
    partner_headers
):

    response = client.get(
        "/api/partners/",
        headers=partner_headers
    )

    assert response.status_code == 403


# Test customer accessing available partners
def test_customer_available_partners(
    client,
    customer_headers
):

    response = client.get(
        "/api/partners/available",
        headers=customer_headers
    )

    assert response.status_code == 403


# Test customer updating partner availability
def test_customer_update_availability(
    client,
    customer_headers
):

    response = client.patch(
        "/api/partners/availability",
        headers=customer_headers,
        json={
            "is_available": True
        }
    )

    assert response.status_code == 403
