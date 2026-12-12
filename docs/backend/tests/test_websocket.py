
import pytest

from starlette.websockets import WebSocketDisconnect


# Test customer WebSocket connection
def test_customer_websocket(
    client,
    customer_headers
):

    token = customer_headers["Authorization"].split(" ")[1]

    with client.websocket_connect(
        "/ws/tracking/2"
    ) as websocket:

        websocket.send_json({
            "token": token
        })

        response = websocket.receive_json()

        assert response["type"] == "tracking_update"
        assert response["data"]["order_id"] == 2


# Test delivery partner WebSocket connection
def test_partner_websocket(
    client,
    partner_headers
):

    token = partner_headers["Authorization"].split(" ")[1]

    with client.websocket_connect(
        "/ws/tracking/2"
    ) as websocket:

        websocket.send_json({
            "token": token
        })

        response = websocket.receive_json()

        assert response["type"] == "tracking_update"
        assert response["data"]["order_id"] == 2


# Test invalid JWT token
def test_websocket_invalid_token(client):

    with client.websocket_connect(
        "/ws/tracking/2"
    ) as websocket:

        websocket.send_json({
            "token": "invalid_token"
        })

        response = websocket.receive_json()

        assert response["type"] == "error"

        with pytest.raises(WebSocketDisconnect) as error:

            websocket.receive_json()

        assert error.value.code == 1008


# Test missing JWT token
def test_websocket_missing_token(client):

    with client.websocket_connect(
        "/ws/tracking/2"
    ) as websocket:

        websocket.send_json({})

        with pytest.raises(WebSocketDisconnect) as error:

            websocket.receive_json()

        assert error.value.code == 1008


# Test nonexistent order
def test_websocket_order_not_found(
    client,
    customer_headers
):

    token = customer_headers["Authorization"].split(" ")[1]

    with client.websocket_connect(
        "/ws/tracking/999999999"
    ) as websocket:

        websocket.send_json({
            "token": token
        })

        response = websocket.receive_json()

        assert response["type"] == "error"

        with pytest.raises(WebSocketDisconnect) as error:

            websocket.receive_json()

        assert error.value.code == 1008


# Test GPS response structure
def test_websocket_location_data(
    client,
    customer_headers
):

    token = customer_headers["Authorization"].split(" ")[1]

    with client.websocket_connect(
        "/ws/tracking/2"
    ) as websocket:

        websocket.send_json({
            "token": token
        })

        response = websocket.receive_json()

        location = response["data"]["location"]

        assert location is not None
        assert location["order_id"] == 2
        assert "latitude" in location
        assert "longitude" in location
        assert "speed" in location
        assert "timestamp" in location


# Test active delivery status
def test_websocket_delivery_status(
    client,
    customer_headers
):

    token = customer_headers["Authorization"].split(" ")[1]

    with client.websocket_connect(
        "/ws/tracking/2"
    ) as websocket:

        websocket.send_json({
            "token": token
        })

        response = websocket.receive_json()

        assert response["data"]["status"] == "out_for_delivery"


# Test completed delivery WebSocket closure
def test_websocket_completed_delivery(
    client,
    customer_headers
):

    token = customer_headers["Authorization"].split(" ")[1]

    with client.websocket_connect(
        "/ws/tracking/1"
    ) as websocket:

        websocket.send_json({
            "token": token
        })

        response = websocket.receive_json()

        assert response["data"]["status"] == "delivered"

        with pytest.raises(WebSocketDisconnect) as error:

            websocket.receive_json()

        assert error.value.code == 1000
