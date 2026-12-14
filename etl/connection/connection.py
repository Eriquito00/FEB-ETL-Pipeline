import os
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

class MongoDBConnection:

    def __init__(self):
        load_dotenv(Path(__file__).resolve().parents[2] / ".env")

        self.uri = os.getenv("MONGO_URI")
        self.client = None

        if not self.uri:
            raise ValueError("MONGO_URI is not configured")

    def connect(self):
        if self.client is None:
            self.client = MongoClient(
                self.uri,
                serverSelectionTimeoutMS=5000
            )

            try:
                self.client.admin.command("ping")
            except Exception:
                self.close()
                raise

        return self.client

    def get_database(self, database_name):
        return self.connect()[database_name]

    def get_collection(self, database_name, collection_name):
        return self.get_database(database_name)[collection_name]

    def close(self):
        if self.client is not None:
            self.client.close()
            self.client = None