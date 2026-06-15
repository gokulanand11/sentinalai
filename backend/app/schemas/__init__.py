"""
Pydantic schemas for request/response validation.
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


# Enums
class UserRole(str, Enum):
    """User roles."""
    ADMIN = "admin"
    ANALYST = "analyst"


class SeverityLevel(str, Enum):
    """Severity levels for incidents."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class EventType(str, Enum):
    """Types of security events."""
    LOGIN_ATTEMPT = "login_attempt"
    FAILED_LOGIN = "failed_login"
    PRIVILEGE_ESCALATION = "privilege_escalation"
    UNAUTHORIZED_ACCESS = "unauthorized_access"
    BRUTE_FORCE = "brute_force"
    SUSPICIOUS_ACTIVITY = "suspicious_activity"
    POLICY_VIOLATION = "policy_violation"
    OTHER = "other"


# User Schemas
class UserBase(BaseModel):
    """Base user schema."""
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    role: UserRole = UserRole.ANALYST


class UserCreate(UserBase):
    """User creation schema."""
    password: str = Field(..., min_length=8)


class UserLogin(BaseModel):
    """User login schema."""
    email: EmailStr
    password: str


class UserResponse(UserBase):
    """User response schema."""
    id: str = Field(alias="_id")
    created_at: datetime
    
    class Config:
        populate_by_name = True


class TokenResponse(BaseModel):
    """Token response schema."""
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# Log Schemas
class LogBase(BaseModel):
    """Base log schema."""
    filename: str
    content: str
    event_type: EventType = EventType.OTHER


class LogCreate(LogBase):
    """Log creation schema."""
    pass


class LogResponse(LogBase):
    """Log response schema."""
    id: str = Field(alias="_id")
    user_id: str
    uploaded_at: datetime
    
    class Config:
        populate_by_name = True


class LogListResponse(BaseModel):
    """Log list response with pagination."""
    total: int
    page: int
    page_size: int
    data: List[LogResponse]


# Incident Schemas
class IncidentBase(BaseModel):
    """Base incident schema."""
    severity: SeverityLevel
    description: str
    risk_score: float = Field(..., ge=0, le=100)


class IncidentCreate(IncidentBase):
    """Incident creation schema."""
    log_id: str
    event_type: EventType
    source_ip: Optional[str] = None
    user_account: Optional[str] = None
    recommendations: Optional[List[str]] = None


class TimelineEntry(BaseModel):
    """Timeline entry schema."""
    timestamp: datetime
    event: str
    severity: SeverityLevel


class IncidentResponse(IncidentBase):
    """Incident response schema."""
    id: str = Field(alias="_id")
    user_id: str
    log_id: str
    event_type: EventType
    source_ip: Optional[str]
    user_account: Optional[str]
    timeline: List[TimelineEntry] = []
    recommendations: List[str] = []
    created_at: datetime
    updated_at: datetime
    
    class Config:
        populate_by_name = True


class IncidentListResponse(BaseModel):
    """Incident list response with pagination."""
    total: int
    page: int
    page_size: int
    data: List[IncidentResponse]


# AI Analysis Schemas
class ThreatDetection(BaseModel):
    """Threat detection result."""
    threat_name: str
    risk_level: SeverityLevel
    risk_score: float
    evidence: List[str]
    indicators: List[str]
    recommendations: List[str]


class AIAnalysisResponse(BaseModel):
    """AI analysis response."""
    log_id: str
    threats_detected: List[ThreatDetection]
    summary: str
    investigation_notes: str
    recommended_actions: List[str]


class ChatMessage(BaseModel):
    """Chat message schema."""
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str


class ChatRequest(BaseModel):
    """Chat request schema."""
    incident_id: Optional[str] = None
    message: str


class ChatResponse(BaseModel):
    """Chat response schema."""
    message: str
    incident_id: Optional[str]


# Report Schemas
class ReportRequest(BaseModel):
    """Report generation request."""
    incident_id: str
    format: str = Field(..., pattern="^(pdf|json)$")


class IncidentReport(BaseModel):
    """Incident report schema."""
    executive_summary: str
    threat_analysis: str
    timeline: List[TimelineEntry]
    indicators_of_compromise: List[str]
    recommendations: List[str]
    risk_assessment: str
    generated_at: datetime


# Dashboard Schemas
class DashboardStats(BaseModel):
    """Dashboard statistics."""
    total_logs: int
    suspicious_events: int
    critical_alerts: int
    investigations: int


class DashboardResponse(BaseModel):
    """Dashboard response."""
    stats: DashboardStats
    recent_activity: List[dict]
    incident_summary: List[dict]
