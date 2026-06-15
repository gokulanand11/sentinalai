from pymongo import MongoClient
from pymongo.database import Database
from app.core.config import get_settings

settings = get_settings()
_client = MongoClient(settings.mongodb_url)
db: Database = _client[settings.database_name]

