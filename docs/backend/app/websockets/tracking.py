
import asyncio

from fastapi import (
    APIRouter,
    WebSocket,
    WebSocketDisconnect,
    HTTPException
)

from fastapi.encoders import jsonable_encoder
from starlette.concurrency import run_in_threadpool

from app.database.postgres import SessionLocal

from app.core.dependencies import get_current_user

from app.services.order_service import get_order_by_id

from app.services.tracking_service import (
    get_latest_location
)


router = APIRouter()


def fetch_tracking_data(order_id, token):

    with SessionLocal() as db:

        user = get_current_user(
            token=token,
            db=db
        )

        order = get_order_by_id(
            order_id,
            user,
            db
        )

        try:

            location = get_latest_location(
                order_id,
                user,
                db
            )

        except HTTPException as error:

            if error.status_code == 404:
                location = None

            else:
                raise

        return {
            "order_id": order.id,
            "status": order.status,
            "location": location
        }


@router.websocket("/ws/tracking/{order_id}")
async def live_tracking(
    websocket: WebSocket,
    order_id: int
):

    await websocket.accept()

    try:

        auth_data = await asyncio.wait_for(
            websocket.receive_json(),
            timeout=10
        )

        if not isinstance(auth_data, dict):

            await websocket.close(code=1008)
            return

        token = auth_data.get("token")

        if not isinstance(token, str) or not token:

            await websocket.close(code=1008)
            return

        previous_data = None

        while True:

            data = await run_in_threadpool(
                fetch_tracking_data,
                order_id,
                token
            )

            if data != previous_data:

                await websocket.send_json(
                    jsonable_encoder({
                        "type": "tracking_update",
                        "data": data
                    })
                )

                previous_data = data

            if data["status"] in [
                "delivered",
                "cancelled"
            ]:

                await websocket.close(code=1000)
                return

            try:

                await asyncio.wait_for(
                    websocket.receive_text(),
                    timeout=2
                )

            except asyncio.TimeoutError:
                pass

    except WebSocketDisconnect:

        return

    except HTTPException as error:

        await websocket.send_json({
            "type": "error",
            "detail": error.detail
        })

        close_code = (
            1008
            if error.status_code in [401, 403, 404]
            else 1011
        )

        await websocket.close(code=close_code)

    except (asyncio.TimeoutError, ValueError):

        await websocket.close(code=1008)

    except Exception:

        await websocket.close(code=1011)
