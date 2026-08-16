import os
from typing import Optional
from pymongo import MongoClient
from pymongo.database import Database
from config import get_settings


class DatabaseConnection:
    """Singleton connection manager for MongoDB."""
    
    _client: Optional[MongoClient] = None
    _db: Optional[Database] = None

    @classmethod
    def get_client(cls, uri: Optional[str] = None) -> MongoClient:
        if cls._client is None:
            mongo_uri = uri or get_settings().MONGODB_URI
            cls._client = MongoClient(mongo_uri, serverSelectionTimeoutMS=1000)
        return cls._client

    @classmethod
    def get_db(cls, db_name: Optional[str] = None) -> Database:
        if cls._db is None:
            name = db_name or get_settings().MONGODB_DB
            cls._db = cls.get_client()[name]
        return cls._db

    @classmethod
    def close(cls) -> None:
        if cls._client is not None:
            cls._client.close()
            cls._client = None
            cls._db = None


def get_db() -> Database:
    return DatabaseConnection.get_db()
