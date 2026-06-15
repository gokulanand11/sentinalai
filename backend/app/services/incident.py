"""
Incident management service.
"""
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone, timedelta
from app.models import IncidentModel, LogModel
from app.services.threat_detection import ThreatDetectionService
from app.schemas import SeverityLevel


class IncidentService:
    """Incident management business logic."""
    
    @staticmethod
    def create_from_threats(user_id: str, log_id: str, threats: List[Dict], log_content: str = "") -> List[dict]:
        """Create incidents from detected threats."""
        incidents = []
        
        for threat in threats:
            incident_data = {
                "severity": threat.get("risk_level", SeverityLevel.MEDIUM),
                "description": f"{threat.get('threat_name', 'Unknown Threat')} - {', '.join(threat.get('indicators', []))}",
                "risk_score": threat.get("risk_score", 50),
                "event_type": "suspicious_activity",
                "source_ip": IncidentService._extract_ip(log_content),
                "user_account": IncidentService._extract_account(log_content),
                "timeline": [
                    {
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "event": threat.get("threat_name", "Suspicious Activity Detected"),
                        "severity": threat.get("risk_level", SeverityLevel.MEDIUM)
                    }
                ],
                "recommendations": threat.get("recommendations", [])
            }
            
            incident = IncidentModel.create(user_id, log_id, incident_data)
            incidents.append(incident)
        
        return incidents
    
    @staticmethod
    def analyze_log_for_incidents(user_id: str, log_id: str) -> List[dict]:
        """Analyze a log and create incidents."""
        log = LogModel.get_by_id(log_id)
        if not log:
            return []
        
        # Detect threats
        threats = ThreatDetectionService.analyze_log(log["content"])
        
        # Create incidents
        incidents = IncidentService.create_from_threats(user_id, log_id, threats, log["content"])
        
        # Mark log as analyzed
        LogModel.update(log_id, {"analyzed": True})
        
        return incidents
    
    @staticmethod
    def get_user_incidents(user_id: str, page: int = 1, page_size: int = 10) -> dict:
        """Get paginated incidents for a user."""
        skip = (page - 1) * page_size
        incidents, total = IncidentModel.get_by_user(user_id, skip, page_size)
        
        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "data": incidents
        }
    
    @staticmethod
    def get_incident_details(incident_id: str) -> Optional[dict]:
        """Get incident details."""
        incident = IncidentModel.get_by_id(incident_id)
        if not incident:
            return None
        
        # Get related log
        if "log_id" in incident:
            log = LogModel.get_by_id(incident["log_id"])
            if log:
                incident["log"] = log
        
        return incident
    
    @staticmethod
    def get_dashboard_stats(user_id: str) -> dict:
        """Get dashboard statistics."""
        # Get incident statistics
        stats = IncidentModel.get_stats(user_id)
        
        # Get log statistics
        logs, total_logs = LogModel.get_by_user(user_id, 0, 1000)
        
        return {
            "total_logs": total_logs,
            "suspicious_events": stats["critical"] + stats["high"],
            "critical_alerts": stats["critical"],
            "investigations": stats["total"],
            "avg_risk_score": stats["avg_risk_score"]
        }
    
    @staticmethod
    def _extract_ip(log_content: str) -> Optional[str]:
        """Extract IP address from log content."""
        import re
        pattern = re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b')
        match = pattern.search(log_content)
        return match.group() if match else None
    
    @staticmethod
    def _extract_account(log_content: str) -> Optional[str]:
        """Extract account name from log content."""
        import re
        # Try to find email
        email_pattern = re.compile(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+')
        match = email_pattern.search(log_content)
        if match:
            return match.group()
        
        # Try to find username
        username_pattern = re.compile(r'user[name]*[=:]?\s*([a-zA-Z0-9_]+)', re.IGNORECASE)
        match = username_pattern.search(log_content)
        return match.group(1) if match else None
