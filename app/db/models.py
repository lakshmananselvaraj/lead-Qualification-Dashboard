from datetime import datetime
from typing import Optional, Dict, Any


class Lead:
    def __init__(
        self,
        id: Optional[str] = None,
        name: Optional[str] = None,
        email: Optional[str] = None,
        company: Optional[str] = None,
        role: Optional[str] = None,
        company_type: Optional[str] = None,
        project_size: Optional[str] = None,
        active_projects: Optional[int] = None,
        timeline: Optional[str] = None,
        source: str = "form",
        email_subject: Optional[str] = None,
        raw_message: Optional[str] = None,
        score: int = 0,
        status: str = "cold",
        llm_confidence: Optional[int] = None,
        intent_analysis: Optional[Dict[str, Any]] = None,
        created_at: Optional[datetime] = None,
    ):
        self.id = id
        self.name = name
        self.email = email
        self.company = company
        self.role = role
        self.company_type = company_type
        self.project_size = project_size
        self.active_projects = active_projects
        self.timeline = timeline
        self.source = source
        self.email_subject = email_subject
        self.raw_message = raw_message
        self.score = score
        self.status = status
        self.llm_confidence = llm_confidence
        self.intent_analysis = intent_analysis
        self.created_at = created_at or datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        data = {
            "name": self.name,
            "email": self.email,
            "company": self.company,
            "role": self.role,
            "company_type": self.company_type,
            "project_size": self.project_size,
            "active_projects": self.active_projects,
            "timeline": self.timeline,
            "source": self.source,
            "email_subject": self.email_subject,
            "raw_message": self.raw_message,
            "score": self.score,
            "status": self.status,
            "llm_confidence": self.llm_confidence,
            "intent_analysis": self.intent_analysis,
            "created_at": self.created_at.isoformat() if isinstance(self.created_at, datetime) else self.created_at,
        }
        # Only include id if it exists (for updates, not inserts)
        if self.id is not None:
            data["id"] = self.id
        return data


class LeadEvent:
    def __init__(
        self,
        id: Optional[str] = None,
        lead_id: str = None,
        event_type: str = None,
        metadata: Optional[Dict[str, Any]] = None,
        created_at: Optional[datetime] = None,
    ):
        self.id = id
        self.lead_id = lead_id
        self.event_type = event_type
        self.metadata = metadata or {}
        self.created_at = created_at or datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        data = {
            "lead_id": self.lead_id,
            "event_type": self.event_type,
            "metadata": self.metadata,
            "created_at": self.created_at.isoformat() if isinstance(self.created_at, datetime) else self.created_at,
        }
        # Only include id if it exists (for updates, not inserts)
        if self.id is not None:
            data["id"] = self.id
        return data

