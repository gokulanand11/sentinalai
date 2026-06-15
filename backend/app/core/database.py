"""
Database connection and initialization module.
"""
from pymongo import MongoClient
from pymongo.database import Database
from app.core.config import get_settings

_db: Database = None


def get_database() -> Database:
    """Get MongoDB database instance."""
    global _db
    if _db is None:
        settings = get_settings()
        client = MongoClient(settings.mongodb_url)
        _db = client[settings.database_name]
    return _db


def close_database():
    """Close database connection."""
    global _db
    if _db is not None:
        _db.client.close()
        _db = None


def init_indexes():
    """Initialize database indexes."""
    db = get_database()
    
    # User collection indexes
    db.users.create_index("email", unique=True)
    
    # Log collection indexes
    db.logs.create_index("user_id")
    db.logs.create_index("uploaded_at")
    db.logs.create_index("severity")
    
    # Incident collection indexes
    db.incidents.create_index("user_id")
    db.incidents.create_index("log_id")
    db.incidents.create_index("severity")
    db.incidents.create_index("created_at")
    
    # Chat history indexes
    db.chat_history.create_index("user_id")
    db.chat_history.create_index("incident_id")
