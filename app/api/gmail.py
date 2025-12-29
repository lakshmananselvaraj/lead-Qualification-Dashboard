from fastapi import APIRouter, HTTPException, status, BackgroundTasks, Query
from typing import Dict, Any
from datetime import datetime

from app.services.gmail_service import GmailService
from app.db.schemas import LeadEmailInput
from app.agents.lead_qualification_agent import LeadQualificationAgent
from app.services.event_service import EventService
from app.db.supabase import get_supabase
from app.core.logger import logger
from app.core.rate_limiter import rate_limit

router = APIRouter()
gmail_service = GmailService()
agent = LeadQualificationAgent()
event_service = EventService()


@router.get("/oauth/authorize")
@rate_limit()
async def gmail_oauth_authorize(
    redirect_uri: str = Query(
        default="http://localhost:8000/api/gmail/oauth/callback",
        description="OAuth redirect URI"
    )
):
    """
    Get Gmail OAuth2 authorization URL and redirect to Google
    """
    try:
        from fastapi.responses import RedirectResponse
        auth_url = gmail_service.get_authorization_url(redirect_uri)
        return RedirectResponse(url=auth_url)
    except Exception as e:
        logger.error(f"Error getting authorization URL: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate authorization URL: {str(e)}"
        )


@router.get("/oauth/callback")
async def gmail_oauth_callback(
    code: str = Query(..., description="Authorization code"),
    redirect_uri: str = Query(
        default="http://localhost:8000/api/gmail/oauth/callback",
        description="OAuth redirect URI"
    )
):
    """
    Handle OAuth2 callback and exchange code for token
    """
    try:
        from fastapi.responses import RedirectResponse
        result = gmail_service.exchange_code_for_token(code, redirect_uri)
        
        # Redirect to frontend success page
        return RedirectResponse(url="http://localhost:3000/oauth/success")
        
    except Exception as e:
        logger.error(f"Error in OAuth callback: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"OAuth authorization failed: {str(e)}"
        )


@router.post("/sync")
@rate_limit()
async def sync_gmail_emails(
    background_tasks: BackgroundTasks,
    max_results: int = Query(10, ge=1, le=50, description="Maximum emails to fetch"),
    hours_back: int = Query(24, ge=1, le=168, description="Hours back to fetch emails (ignored, for compatibility)")
):
    """
    Sync new emails from Gmail and create leads
    """
    try:
        logger.info(f"Starting Gmail sync (max: {max_results})")
        
        emails = await gmail_service.fetch_new_emails(max_results=max_results)
        
        if not emails:
            return {
                "status": "success",
                "message": "No new emails to process",
                "processed": 0,
                "leads_created": 0
            }
        
        leads_created = 0
        errors = []
        
        for email_data in emails:
            try:
                # Create lead from email
                email_input = LeadEmailInput(
                    sender_email=email_data['sender_email'],
                    sender_name=email_data.get('sender_name'),
                    subject=email_data['subject'],
                    body=email_data['body']
                )
                
                lead = await agent.qualify_email_lead(email_input)
                
                # Add email_subject to lead
                lead_dict = lead.to_dict()
                lead_dict['email_subject'] = email_data['subject']
                
                # Save to database
                supabase = get_supabase()
                result = supabase.table("lead_scores").insert(lead_dict).execute()
                
                if result.data:
                    lead.id = result.data[0]["id"]
                    leads_created += 1
                    
                    # Create events based on lead score
                    background_tasks.add_task(
                        create_lead_events,
                        lead.id,
                        lead.score
                    )
                    
                    # Apply qualification rules
                    applicable_rules = agent.get_rules_to_apply(lead)
                    for rule_info in applicable_rules:
                        await event_service.create_event(
                            lead_id=lead.id,
                            event_type=rule_info["action"]["event_type"],
                            metadata=rule_info["action"]
                        )
                    
                    logger.info(f"Lead created from Gmail: {lead.id} - {email_data['sender_email']}")
                else:
                    errors.append({
                        'email': email_data['sender_email'],
                        'error': 'Failed to save lead'
                    })
                    
            except Exception as e:
                logger.error(f"Error processing email from {email_data['sender_email']}: {str(e)}")
                errors.append({
                    'email': email_data['sender_email'],
                    'error': str(e)
                })
        
        return {
            "status": "success",
            "message": f"Gmail sync completed",
            "processed": len(emails),
            "leads_created": leads_created,
            "errors": errors if errors else None
        }
        
    except Exception as e:
        logger.error(f"Error syncing Gmail: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Gmail sync failed: {str(e)}"
        )


@router.get("/status")
async def get_gmail_status():
    """
    Get Gmail integration status
    """
    try:
        status_data = gmail_service.get_sync_status()
        return status_data
    except Exception as e:
        logger.error(f"Error getting Gmail status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get Gmail status: {str(e)}"
        )


async def create_lead_events(lead_id: str, score: int):
    """
    Create automated events based on lead score
    """
    try:
        event_type = None
        metadata = {"score": score, "automated": True}
        
        if score >= 80:
            event_type = "hot_lead_detected"
            metadata["priority"] = "high"
            metadata["action"] = "immediate_followup"
        elif score >= 50:
            event_type = "nurture_started"
            metadata["priority"] = "medium"
            metadata["action"] = "schedule_followup"
        else:
            event_type = "lead_archived"
            metadata["priority"] = "low"
            metadata["action"] = "monitor"
        
        await event_service.create_event(
            lead_id=lead_id,
            event_type=event_type,
            metadata=metadata
        )
        
        logger.info(f"Automated event created: {event_type} for lead {lead_id}")
        
    except Exception as e:
        logger.error(f"Error creating automated events: {str(e)}")

