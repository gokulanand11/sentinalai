"""
Log processing and management service.
"""
import csv
import json
from typing import Optional, List, Dict, Any
from app.models import LogModel, IncidentModel
from app.schemas import EventType


class LogService:
    """Log management business logic."""
    
    @staticmethod
    def parse_log_file(filename: str, content: str) -> tuple:
        """Parse uploaded log file and extract events."""
        extension = filename.split('.')[-1].lower()
        
        if extension == 'csv':
            return LogService._parse_csv(content)
        elif extension == 'json':
            return LogService._parse_json(content)
        else:  # .log, .txt
            return LogService._parse_text(content)
    
    @staticmethod
    def _parse_csv(content: str) -> tuple:
        """Parse CSV log file."""
        lines = content.strip().split('\n')
        reader = csv.DictReader(lines)
        events = []
        
        for row in reader:
            events.append(row)
        
        return events, EventType.OTHER
    
    @staticmethod
    def _parse_json(content: str) -> tuple:
        """Parse JSON log file."""
        try:
            data = json.loads(content)
            if isinstance(data, list):
                return data, EventType.OTHER
            else:
                return [data], EventType.OTHER
        except:
            return [], EventType.OTHER
    
    @staticmethod
    def _parse_text(content: str) -> tuple:
        """Parse text log file."""
        lines = content.strip().split('\n')
        events = []
        
        for line in lines:
            if line.strip():
                events.append({"message": line})
        
        return events, EventType.OTHER
    
    @staticmethod
    def create_log(user_id: str, filename: str, content: str) -> dict:
        """Create a new log entry."""
        # Parse log content
        events, event_type = LogService.parse_log_file(filename, content)
        
        # Create log record
        log = LogModel.create(user_id, filename, content, event_type.value)
        
        return log
    
    @staticmethod
    def get_user_logs(user_id: str, page: int = 1, page_size: int = 10) -> dict:
        """Get paginated logs for a user."""
        skip = (page - 1) * page_size
        logs, total = LogModel.get_by_user(user_id, skip, page_size)
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "data": logs
        }
    
    @staticmethod
    def search_logs(user_id: str, filters: dict, page: int = 1, page_size: int = 10) -> dict:
        """Search logs with filters."""
        skip = (page - 1) * page_size
        query = {}
        
        if "event_type" in filters:
            query["event_type"] = filters["event_type"]
        
        if "filename" in filters:
            query["filename"] = {"$regex": filters["filename"], "$options": "i"}
        
        logs, total = LogModel.search(user_id, query, skip, page_size)
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "data": logs
        }
    
    @staticmethod
    def get_log_details(log_id: str) -> Optional[dict]:
        """Get detailed log information."""
        log = LogModel.get_by_id(log_id)
        if not log:
            return None
        
        # Get related incidents
        incidents = IncidentModel.get_by_log(log_id)
        log["incidents"] = incidents
        
        return log
