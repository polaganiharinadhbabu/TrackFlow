
# Test customer orders
def test_customer_orders(client, customer_headers):

    response = client.get(
        "/api/orders/",
        headers=customer_headers
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


# Test order details
def test_order_details(client, customer_headers):

    response = client.get(
        "/api/orders/2",
        headers=customer_headers
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == 2
    assert "status" in data
    assert "pickup_address" in data
    assert "delivery_address" in data
    assert "total_amount" in data


# Test order status history
def test_order_history(client, customer_headers):

    response = client.get(
        "/api/orders/2/history",
        headers=customer_headers
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert len(response.json()) > 0


# Test nonexistent order
def test_order_not_found(client, customer_headers):

    response = client.get(
        "/api/orders/999999999",
        headers=customer_headers
    )

    assert response.status_code == 404


# Test orders without authentication
def test_orders_without_token(client):

    response = client.get("/api/orders/")

    assert response.status_code == 401


# Test customer confirming an order
def test_customer_confirm_order(client, customer_headers):

    response = client.patch(
        "/api/orders/2/confirm",
        headers=customer_headers
    )

    assert response.status_code == 403


# Test partner creating an order
def test_partner_create_order(client, partner_headers):

    response = client.post(
        "/api/orders/",
        headers=partner_headers,
        json={
            "pickup_address": "Vijayawada",
            "delivery_address": "Machilipatnam",
            "items": [
                {
                    "item_name": "Test Product",
                    "quantity": 1,
                    "price": 500
                }
            ]
        }
    )

    assert response.status_code == 403


# Test invalid order input
def test_invalid_order_data(client, customer_headers):

    response = client.post(
        "/api/orders/",
        headers=customer_headers,
        json={}
    )

    assert response.status_code == 422


# Test cancelling a completed order
def test_cancel_delivered_order(client, customer_headers):

    response = client.patch(
        "/api/orders/1/cancel",
        headers=customer_headers
    )

    assert response.status_code == 409


# Test partner assigned order access
def test_partner_assigned_order(client, partner_headers):

    response = client.get(
        "/api/orders/2",
        headers=partner_headers
    )

    assert response.status_code == 200
    assert response.json()["id"] == 2
