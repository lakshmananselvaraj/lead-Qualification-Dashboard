from fastapi import APIRouter, HTTPException, status
from typing import List
from datetime import datetime

from app.db.schemas import (
    LeadFormInput, 
    LeadEmailInput, 
    LeadResponse
)
from app.agents.lead_qualification_agent import LeadQualificationAgent
from app.agents.rule_engine import RuleEngine
from app.services.event_service import EventService
from app.db.supabase import get_supabase
from app.core.logger import logger

router = APIRouter()
agent = LeadQualificationAgent()
rule_engine = RuleEngine()
event_service = EventService()


@router.post("/form", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
async def create_lead_from_form(form_data: LeadFormInput):
    try:
        logger.info(f"Received form submission from {form_data.email}")
        
        lead = await agent.qualify_form_lead(form_data)
        
        supabase = get_supabase()
        result = supabase.table("lead_scores").insert(lead.to_dict()).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save lead"
            )
        
        lead.id = result.data[0]["id"]
        
        applicable_rules = agent.get_rules_to_apply(lead)
        for rule_info in applicable_rules:
            await event_service.create_event(
                lead_id=lead.id,
                event_type=rule_info["action"]["event_type"],
                metadata=rule_info["action"]
            )
        
        logger.info(f"Lead created successfully: {lead.id}")
        
        return LeadResponse(
            id=lead.id,
            name=lead.name,
            email=lead.email,
            company=lead.company,
            role=lead.role,
            company_type=lead.company_type,
            project_size=lead.project_size,
            active_projects=lead.active_projects,
            timeline=lead.timeline,
            source=lead.source,
            email_subject=lead.email_subject,
            raw_message=lead.raw_message,
            score=lead.score,
            status=lead.status,
            llm_confidence=lead.llm_confidence,
            intent_analysis=lead.intent_analysis,
            created_at=datetime.fromisoformat(lead.created_at) if isinstance(lead.created_at, str) else lead.created_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating lead from form: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.post("/email", response_model=LeadResponse, status_code=status.HTTP_201_CREATED)
async def create_lead_from_email(email_data: LeadEmailInput):
    try:
        logger.info(f"Received email from {email_data.sender_email}")
        
        lead = await agent.qualify_email_lead(email_data)
        
        supabase = get_supabase()
        result = supabase.table("lead_scores").insert(lead.to_dict()).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save lead"
            )
        
        lead.id = result.data[0]["id"]
        
        applicable_rules = agent.get_rules_to_apply(lead)
        for rule_info in applicable_rules:
            await event_service.create_event(
                lead_id=lead.id,
                event_type=rule_info["action"]["event_type"],
                metadata=rule_info["action"]
            )
        
        logger.info(f"Email lead created successfully: {lead.id}")
        
        return LeadResponse(
            id=lead.id,
            name=lead.name,
            email=lead.email,
            company=lead.company,
            role=lead.role,
            company_type=lead.company_type,
            project_size=lead.project_size,
            active_projects=lead.active_projects,
            timeline=lead.timeline,
            source=lead.source,
            email_subject=lead.email_subject,
            raw_message=lead.raw_message,
            score=lead.score,
            status=lead.status,
            llm_confidence=lead.llm_confidence,
            intent_analysis=lead.intent_analysis,
            created_at=datetime.fromisoformat(lead.created_at) if isinstance(lead.created_at, str) else lead.created_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating lead from email: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(lead_id: str):
    try:
        supabase = get_supabase()
        result = supabase.table("lead_scores").select("*").eq("id", lead_id).execute()
        
        if not result.data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Lead not found"
            )
        
        lead_data = result.data[0]
        return LeadResponse(**lead_data)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving lead: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )

