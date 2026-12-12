
from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from app.routes.auth import router as auth_router
from app.core.config import settings
from app.database.postgres import engine
from app.database.mongodb import mongo_client
from app.routes.partners import router as partner_router
from app.routes.admin import router as admin_router
from app.routes.orders import router as order_router
from app.routes.assignments import router as assignment_router
from app.routes.tracking import router as tracking_router
from app.websockets.tracking import router as websocket_router
from app.routes.notifications import router as notifications_router
app = FastAPI(
    title="TrackFlow API",
    description="Real-Time Delivery Tracking System",
    version="1.0.0"
)

app.include_router(auth_router)
app.include_router(partner_router)
app.include_router(admin_router)
app.include_router(order_router)
app.include_router(assignment_router)
app.include_router(tracking_router)
app.include_router(websocket_router)
app.include_router(notifications_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/")
def home():

    return {
        "message": "Welcome to TrackFlow API"
    }


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }


@app.get("/health/database")
def database_health(response: Response):

    postgres_status = "disconnected"
    mongodb_status = "disconnected"

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        postgres_status = "connected"

    except Exception:
        pass

    try:
        mongo_client.admin.command("ping")

        mongodb_status = "connected"

    except Exception:
        pass

    if (
        postgres_status != "connected"
        or mongodb_status != "connected"
    ):
        response.status_code = 503

    return {
        "postgresql": postgres_status,
        "mongodb": mongodb_status
    }
