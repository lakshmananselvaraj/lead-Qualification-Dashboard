from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict, Any
from datetime import datetime


class LeadFormInput(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    email: EmailStr
    company: Optional[str] = Field(None, max_length=200)
    role: Optional[str] = Field(None, max_length=100)
    company_type: Optional[str] = Field(None, max_length=100)
    project_size: Optional[str] = Field(None, max_length=100)
    active_projects: Optional[int] = Field(None, ge=0)
    timeline: Optional[str] = Field(None, max_length=100)
    message: Optional[str] = Field(None, max_length=5000)


class LeadEmailInput(BaseModel):
    sender_email: EmailStr
    sender_name: Optional[str] = None
    subject: str
    body: str = Field(..., min_length=1, max_length=50000)


class LeadResponse(BaseModel):
    id: int
    name: Optional[str]
    email: Optional[str]
    company: Optional[str]
    role: Optional[str]
    company_type: Optional[str]
    project_size: Optional[str]
    active_projects: Optional[int]
    timeline: Optional[str]
    source: str
    email_subject: Optional[str]
    raw_message: Optional[str]
    score: int
    status: str
    llm_confidence: Optional[int]
    intent_analysis: Optional[Dict[str, Any]]
    created_at: datetime


class LeadAnalysis(BaseModel):
    intent: str
    urgency: str
    buying_signals: list[str]
    extracted_info: Dict[str, Any]


class DashboardSummary(BaseModel):
    total_leads: int
    hot_leads: int
    warm_leads: int
    cold_leads: int
    avg_score: float
    recent_leads_count: int


class LeadEventCreate(BaseModel):
    lead_id: int
    event_type: str
    metadata: Optional[Dict[str, Any]] = None


class LeadEventResponse(BaseModel):
    id: int
    lead_id: int
    event_type: str
    metadata: Dict[str, Any]
    created_at: datetime

