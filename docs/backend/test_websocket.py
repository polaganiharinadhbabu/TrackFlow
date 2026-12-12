
import asyncio
import json

from getpass import getpass
import websockets


async def test_tracking():

    order_id = int(input("Enter Order ID: "))

    token = getpass("Enter JWT Access Token: ").strip()

    url = (
        f"ws://127.0.0.1:8000"
        f"/ws/tracking/{order_id}"
    )

    try:

        async with websockets.connect(url) as websocket:

            print("WebSocket connected!")

            await websocket.send(
                json.dumps({
                    "token": token
                })
            )

            async for message in websocket:

                data = json.loads(message)

                print(
                    json.dumps(
                        data,
                        indent=4
                    )
                )

    except websockets.exceptions.ConnectionClosed as error:

        print("Connection closed:", error.code)

    except Exception as error:

        print("Error:", type(error).__name__)


if __name__ == "__main__":
    asyncio.run(test_tracking())
