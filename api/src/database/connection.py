import os

from pathlib import Path
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient

load_dotenv(Path(__file__).resolve().parents[3] / ".env")

class MongoDBConnection:
    def __init__(self):
        self.client = None

    async def connect(self):
        self.client = AsyncIOMotorClient(
            host=os.getenv("MONGO_HOST", "localhost"),
            port=int(os.getenv("MONGO_PORT", 27017)),
            username=os.getenv("MONGO_USER"),
            password=os.getenv("MONGO_PASSWORD"),
            authSource="admin"
        )

        await self.client.admin.command("ping")

        print("MongoDB connection established")

    def get_database(self, database: str):
        if self.client is None:
            raise RuntimeError("MongoDB is not connected")

        return self.client[database]

    def get_collection(self, database: str, collection: str):
        return self.get_database(database)[collection]

    def close(self):
        if self.client is not None:
            self.client.close()
            self.client = None

            print("MongoDB connection closed")


mongo = MongoDBConnection()