
import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv(override=True)

try:
    client = MongoClient(
        os.getenv("MONGODB_URL"),
        serverSelectionTimeoutMS=5000
    )

    client.admin.command("ping")

    db = client[os.getenv("MONGODB_DB")]

    print("MongoDB connected successfully!")
    print("Database Name:", db.name)

    client.close()

except Exception as e:
    print("MongoDB connection failed:", type(e).__name__)
