from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List, Dict
from datetime import datetime
from bson import ObjectId


class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if isinstance(v, ObjectId):
            return v
        if isinstance(v, str):
            if not ObjectId.is_valid(v):
                raise ValueError("Invalid ObjectId")
            return ObjectId(v)
        raise ValueError("Invalid ObjectId")


class UserBase(BaseModel):
    name: str
    email: EmailStr
    role: str = "security_analyst"


class UserCreate(UserBase):
    password: str


class UserInDB(UserBase):
    id: str
    created_at: datetime
    hashed_password: str


class UserResponse(UserBase):
    id: str
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse


class TokenData(BaseModel):
    email: Optional[str] = None
    role: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str = "security_analyst"


class UserModel(BaseModel):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    name: str
    email: EmailStr
    password: str
    role: str = "security_analyst"
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True


class LogBase(BaseModel):
    filename: str
    content: str
    file_type: str = "plain"


class LogModel(LogBase):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    uploaded_by: Optional[str] = None
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
    file_size: int = 0
    line_count: int = 0

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True


class LogResponse(LogBase):
    id: str
    uploaded_by: Optional[str] = None
    uploaded_at: datetime
    file_size: int
    line_count: int


class IncidentBase(BaseModel):
    severity: str
    description: str
    risk_score: float
    threat_type: str
    source_ip: Optional[str] = None
    log_id: Optional[str] = None


class IncidentModel(IncidentBase):
    id: Optional[PyObjectId] = Field(default_factory=PyObjectId, alias="_id")
    timeline: list = []
    recommendations: list = []
    ai_analysis: Optional[str] = None
    status: str = "open"
    assigned_to: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True


class IncidentResponse(IncidentBase):
    id: str
    timeline: list
    recommendations: list
    ai_analysis: Optional[str] = None
    status: str
    assigned_to: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class ThreatDetection(BaseModel):
    threat_name: str
    risk_score: float
    severity: str
    description: str
    evidence: List[str]
    timeline: List[Dict]
    recommendations: List[str]
    related_ips: List[str] = []
    related_users: List[str] = []
    first_seen: Optional[str] = None
    last_seen: Optional[str] = None


class AIAnalysisRequest(BaseModel):
    log_content: str
    context: Optional[str] = None


class AIAnalysisResponse(BaseModel):
    threat_name: str
    risk_level: str
    evidence: List[str]
    timeline: List[Dict]
    recommendations: List[str]
    summary: str


class AIChatRequest(BaseModel):
    message: str
    log_id: Optional[str] = None
    conversation_history: List[Dict] = []


class AIChatResponse(BaseModel):
    response: str
    sources: List[str] = []


class ReportRequest(BaseModel):
    incident_ids: List[str]
    title: str
    include_timeline: bool = True
    include_iocs: bool = True
    include_recommendations: bool = True


class ReportResponse(BaseModel):
    title: str
    executive_summary: str
    threat_analysis: str
    timeline: List[Dict]
    indicators_of_compromise: List[str]
    recommendations: List[str]
    risk_assessment: str
    generated_at: datetime
