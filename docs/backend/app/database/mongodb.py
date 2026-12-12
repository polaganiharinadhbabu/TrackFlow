
import certifi

from pymongo import MongoClient, ASCENDING, DESCENDING
from app.core.config import settings


mongo_client = MongoClient(
    settings.MONGODB_URL,
    serverSelectionTimeoutMS=30000,
    connectTimeoutMS=20000,
    tls=True,
    tlsCAFile=certifi.where(),
    tz_aware=True
)


mongo_db = mongo_client[settings.MONGODB_DB]

tracking_collection = mongo_db["tracking_locations"]

events_collection = mongo_db["delivery_events"]


def get_mongo_db():
    return mongo_db


def create_tracking_indexes():

    tracking_collection.create_index([
        ("order_id", ASCENDING),
        ("timestamp", DESCENDING)
    ])

    tracking_collection.create_index([
        ("partner_id", ASCENDING),
        ("timestamp", DESCENDING)
    ])

    print("Tracking indexes created successfully!")
