from typing import Dict, Any, Optional
from app.services.llm_service import LLMService
from app.agents.scoring_engine import ScoringEngine
from app.agents.rule_engine import RuleEngine
from app.db.models import Lead
from app.db.schemas import LeadFormInput, LeadEmailInput, LeadAnalysis
from app.services.email_parser import EmailParser
from app.core.logger import logger


class LeadQualificationAgent:
    def __init__(self):
        self.llm_service = LLMService()
        self.scoring_engine = ScoringEngine()
        self.rule_engine = RuleEngine()
        self.email_parser = EmailParser()

    async def qualify_form_lead(self, form_data: LeadFormInput) -> Lead:
        try:
            logger.info(f"Qualifying form lead: {form_data.email}")
            
            lead = Lead(
                name=form_data.name,
                email=form_data.email,
                company=form_data.company,
                role=form_data.role,
                company_type=form_data.company_type,
                project_size=form_data.project_size,
                active_projects=form_data.active_projects,
                timeline=form_data.timeline,
                source="form",
                raw_message=form_data.message,
            )
            
            analysis = await self._analyze_lead(lead)
            
            score = self.scoring_engine.calculate_score(lead, analysis)
            status = self.scoring_engine.classify_lead(score)
            
            lead.score = score
            lead.status = status
            
            logger.info(f"Lead qualified: {lead.email} - Score: {score}, Status: {status}")
            return lead
            
        except Exception as e:
            logger.error(f"Error qualifying form lead: {str(e)}")
            raise

    async def qualify_email_lead(self, email_data: LeadEmailInput) -> Lead:
        try:
            logger.info(f"Qualifying email lead: {email_data.sender_email}")
            
            # Get email intent analysis first
            intent_analysis = await self.llm_service.analyze_email_intent(
                email_subject=email_data.subject,
                email_body=email_data.body,
                sender_info={
                    'name': email_data.sender_name,
                    'email': email_data.sender_email
                }
            )
            
            extracted = await self.email_parser.parse_email(
                email_data.sender_email,
                email_data.sender_name,
                email_data.subject,
                email_data.body
            )
            
            lead = Lead(
                name=extracted.get("name") or email_data.sender_name,
                email=email_data.sender_email,
                company=extracted.get("company"),
                role=extracted.get("role"),
                company_type=extracted.get("company_type"),
                project_size=extracted.get("project_size") or intent_analysis.get("project_scale"),
                active_projects=extracted.get("active_projects"),
                timeline=extracted.get("timeline") or intent_analysis.get("urgency"),
                source="email",
                raw_message=f"{email_data.subject}\n\n{email_data.body}",
            )
            
            # Store intent analysis in lead
            lead.intent_analysis = intent_analysis
            
            analysis = await self._analyze_lead(lead)
            
            # Adjust score based on intent analysis
            base_score = self.scoring_engine.calculate_score(lead, analysis)
            intent_boost = int(intent_analysis.get("buying_intent", 50) * 0.2)  # Up to 20 point boost
            score = min(100, base_score + intent_boost)
            
            status = self.scoring_engine.classify_lead(score)
            
            lead.score = score
            lead.status = status
            lead.llm_confidence = intent_analysis.get("confidence_score", 70)
            
            logger.info(f"Email lead qualified: {lead.email} - Score: {score}, Status: {status}, Confidence: {lead.llm_confidence}%")
            return lead
            
        except Exception as e:
            logger.error(f"Error qualifying email lead: {str(e)}")
            raise

    async def qualify_instagram_lead(self, lead_data: dict) -> Lead:
        """Qualify a lead from Instagram comment"""
        try:
            # Create lead object
            lead = Lead(
                name=lead_data.get("name", "Unknown"),
                email=lead_data.get("email"),
                phone=lead_data.get("phone"),
                company=lead_data.get("company"),
                role=lead_data.get("role"),
                company_type=lead_data.get("company_type"),
                project_size=lead_data.get("project_size"),
                active_projects=lead_data.get("active_projects"),
                timeline=lead_data.get("timeline"),
                source="instagram",
                email_subject=lead_data.get("email_subject"),
                raw_message=lead_data.get("raw_message", ""),
                score=50,  # Base score
                status="new"
            )
            
            # Analyze with LLM
            analysis = await self._analyze_lead(lead)
            
            # Store intent analysis
            lead.intent_analysis = {
                "intent": analysis.intent,
                "urgency": analysis.urgency,
                "buying_signals": analysis.buying_signals,
                "extracted_info": analysis.extracted_info
            }
            
            # Calculate base score
            score = self.scoring_engine.calculate_score(lead)
            
            # Add intent-based boost
            intent_boost = {
                "demo_request": 20,
                "pricing_inquiry": 15,
                "partnership": 10,
                "general_inquiry": 5,
                "support": 0
            }.get(analysis.intent, 0)
            
            score += intent_boost
            lead.score = min(score, 100)  # Cap at 100
            
            # Classify status
            if lead.score >= 80:
                lead.status = "hot"
            elif lead.score >= 60:
                lead.status = "warm"
            else:
                lead.status = "cold"
            
            # Store confidence
            lead.llm_confidence = 85  # Instagram comments typically have good context
            
            logger.info(f"Instagram lead qualified: {lead.name} - Score: {score}, Status: {lead.status}, Confidence: {lead.llm_confidence}%")
            return lead
            
        except Exception as e:
            logger.error(f"Error qualifying Instagram lead: {str(e)}")
            raise

    async def _analyze_lead(self, lead: Lead) -> LeadAnalysis:
        try:
            prompt = self._build_analysis_prompt(lead)
            response = await self.llm_service.analyze(prompt)
            
            analysis = LeadAnalysis(
                intent=response.get("intent", "unknown"),
                urgency=response.get("urgency", "low"),
                buying_signals=response.get("buying_signals", []),
                extracted_info=response.get("extracted_info", {})
            )
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing lead: {str(e)}")
            return LeadAnalysis(
                intent="unknown",
                urgency="low",
                buying_signals=[],
                extracted_info={}
            )

    def _build_analysis_prompt(self, lead: Lead) -> str:
        context = f"""
Analyze this lead for a construction management SaaS platform.

Lead Information:
- Name: {lead.name}
- Email: {lead.email}
- Company: {lead.company}
- Role: {lead.role}
- Company Type: {lead.company_type}
- Project Size: {lead.project_size}
- Active Projects: {lead.active_projects}
- Timeline: {lead.timeline}
- Message: {lead.raw_message}

Extract and analyze:
1. Intent (demo_request, pricing_inquiry, general_inquiry, partnership, support)
2. Urgency (high, medium, low)
3. Buying signals (list keywords like "pricing", "demo", "implementation", "rollout", etc.)
4. Any additional relevant information

Return a JSON object with: intent, urgency, buying_signals (array), extracted_info (object).
"""
        return context

    def get_rules_to_apply(self, lead: Lead) -> list:
        return self.rule_engine.get_applicable_rules(lead)

