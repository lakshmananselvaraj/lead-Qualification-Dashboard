from typing import Dict, Any
from app.db.models import Lead
from app.db.schemas import LeadAnalysis
from app.core.logger import logger


class ScoringEngine:
    ROLE_WEIGHTS = {
        "owner": 25,
        "ceo": 25,
        "founder": 25,
        "project manager": 20,
        "pm": 20,
        "director": 18,
        "manager": 15,
        "engineer": 10,
        "developer": 8,
    }
    
    PROJECT_SIZE_WEIGHTS = {
        "enterprise": 25,
        "large": 20,
        "medium": 15,
        "small": 10,
    }
    
    TIMELINE_WEIGHTS = {
        "immediate": 20,
        "this month": 18,
        "this quarter": 15,
        "next quarter": 12,
        "next year": 8,
        "exploring": 5,
    }
    
    COMPANY_TYPE_WEIGHTS = {
        "general contractor": 15,
        "builder": 15,
        "infrastructure": 12,
        "residential": 10,
        "commercial": 10,
    }
    
    BUYING_SIGNAL_KEYWORDS = {
        "pricing": 5,
        "demo": 5,
        "trial": 4,
        "implementation": 5,
        "rollout": 5,
        "migration": 4,
        "integration": 4,
        "onboarding": 4,
        "contract": 5,
        "purchase": 5,
        "budget": 4,
        "cost": 3,
    }

    def calculate_score(self, lead: Lead, analysis: LeadAnalysis) -> int:
        try:
            score = 0
            
            score += self._score_role(lead.role)
            score += self._score_project_size(lead.project_size)
            score += self._score_timeline(lead.timeline)
            score += self._score_company_type(lead.company_type)
            score += self._score_active_projects(lead.active_projects)
            score += self._score_urgency(analysis.urgency)
            score += self._score_buying_signals(analysis.buying_signals)
            score += self._score_intent(analysis.intent)
            
            score = min(100, max(0, score))
            
            logger.info(f"Calculated score: {score} for lead {lead.email}")
            return score
            
        except Exception as e:
            logger.error(f"Error calculating score: {str(e)}")
            return 0

    def _score_role(self, role: str) -> int:
        if not role:
            return 0
        
        role_lower = role.lower()
        for key, weight in self.ROLE_WEIGHTS.items():
            if key in role_lower:
                return weight
        return 5

    def _score_project_size(self, project_size: str) -> int:
        if not project_size:
            return 0
        
        size_lower = project_size.lower()
        for key, weight in self.PROJECT_SIZE_WEIGHTS.items():
            if key in size_lower:
                return weight
        return 5

    def _score_timeline(self, timeline: str) -> int:
        if not timeline:
            return 0
        
        timeline_lower = timeline.lower()
        for key, weight in self.TIMELINE_WEIGHTS.items():
            if key in timeline_lower:
                return weight
        return 5

    def _score_company_type(self, company_type: str) -> int:
        if not company_type:
            return 0
        
        type_lower = company_type.lower()
        for key, weight in self.COMPANY_TYPE_WEIGHTS.items():
            if key in type_lower:
                return weight
        return 5

    def _score_active_projects(self, active_projects: int) -> int:
        if not active_projects:
            return 0
        
        if active_projects >= 10:
            return 10
        elif active_projects >= 5:
            return 8
        elif active_projects >= 2:
            return 5
        else:
            return 2

    def _score_urgency(self, urgency: str) -> int:
        urgency_map = {
            "high": 10,
            "medium": 6,
            "low": 2,
        }
        return urgency_map.get(urgency.lower(), 0)

    def _score_buying_signals(self, buying_signals: list) -> int:
        score = 0
        for signal in buying_signals:
            signal_lower = signal.lower()
            for keyword, weight in self.BUYING_SIGNAL_KEYWORDS.items():
                if keyword in signal_lower:
                    score += weight
        return min(score, 20)

    def _score_intent(self, intent: str) -> int:
        intent_map = {
            "demo_request": 10,
            "pricing_inquiry": 10,
            "partnership": 8,
            "general_inquiry": 5,
            "support": 3,
        }
        return intent_map.get(intent.lower(), 0)

    def classify_lead(self, score: int) -> str:
        if score >= 70:
            return "hot"
        elif score >= 40:
            return "warm"
        else:
            return "cold"

