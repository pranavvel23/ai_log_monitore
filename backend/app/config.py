import os
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = "logs"

try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=1500)
    client.admin.command('ping')
    db = client[DB_NAME]
    logs_collection = db["logs"]
    print("Successfully connected to MongoDB server.")
except (ServerSelectionTimeoutError, Exception) as e:
    print(f"MongoDB connection failed: {e}. Falling back to local JSON database.")
    from app.mock_db import MockCollection
    logs_collection = MockCollection()



def get_cors():
    return {
        "allow_origins": ["http://localhost:3000", "http://127.0.0.1:3000"],
        "allow_credentials": True,
        "allow_methods": ["*"],
        "allow_headers": ["*"],
    }
