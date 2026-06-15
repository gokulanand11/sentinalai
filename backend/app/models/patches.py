"""
Fix missing model methods.
This file patches the models to add methods referenced in other modules.
"""
from app.models import LogModel, IncidentModel
from bson import ObjectId
from app.core.database import get_database


# Add missing methods to LogModel
def delete(self, log_id: str) -> bool:
    """Delete a log by ID."""
    db = get_database()
    try:
        result = db["logs"].delete_one({"_id": ObjectId(log_id)})
        return result.deleted_count > 0
    except:
        return False


LogModel.delete = classmethod(lambda cls, log_id: delete(cls, log_id))


# Add missing methods to IncidentModel  
def delete_by_log(cls, log_id: str) -> int:
    """Delete all incidents for a log."""
    db = get_database()
    try:
        result = db["incidents"].delete_many({"log_id": log_id})
        return result.deleted_count
    except:
        return 0


IncidentModel.delete_by_log = classmethod(delete_by_log)
