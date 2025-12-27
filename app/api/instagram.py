from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from typing import Dict, Any

from app.services.instagram_service import InstagramService
from app.agents.lead_qualification_agent import LeadQualificationAgent
from app.services.event_service import EventService
from app.core.config import settings
from app.core.logger import logger
from app.core.rate_limiter import rate_limit
from app.db.supabase import get_supabase

router = APIRouter(prefix="/instagram", tags=["Instagram"])


@router.get("/status")
async def get_instagram_status():
    """Check Instagram integration status"""
    return {
        "enabled": settings.INSTAGRAM_ENABLED,
        "configured": bool(settings.INSTAGRAM_ACCESS_TOKEN)
    }


@router.post("/sync")
@rate_limit()
async def sync_instagram_comments(
    background_tasks: BackgroundTasks,
    hours_back: int = 24
):
    """
    Sync Instagram comments and create leads
    
    - Fetches recent Instagram post comments
    - Filters for lead intent keywords
    - Creates leads from qualifying comments
    - Runs qualification and scoring
    """
    if not settings.INSTAGRAM_ENABLED:
        raise HTTPException(
            status_code=503,
            detail="Instagram integration is disabled. Set INSTAGRAM_ENABLED=true in .env"
        )
    
    if not settings.INSTAGRAM_ACCESS_TOKEN:
        raise HTTPException(
            status_code=400,
            detail="Instagram access token not configured"
        )
    
    try:
        instagram_service = InstagramService()
        agent = LeadQualificationAgent()
        event_service = EventService()
        supabase = get_supabase()
        
        stats = {
            "comments_processed": 0,
            "leads_created": 0,
            "errors": []
        }
        
        # Process comments and create leads
        for lead_data in instagram_service.fetch_and_process_comments(hours_back):
            try:
                # Qualify the lead
                qualified_lead = await agent.qualify_instagram_lead(lead_data)
                
                # Store in database
                result = supabase.table("lead_scores").insert(qualified_lead.to_dict()).execute()
                
                if result.data:
                    lead = result.data[0]
                    lead_id = lead["id"]
                    stats["leads_created"] += 1
                    
                    # Create events in background
                    background_tasks.add_task(
                        create_lead_events,
                        lead_id,
                        qualified_lead.score,
                        event_service
                    )
                    
                    logger.info(f"Created lead from Instagram comment: ID {lead_id}, Score: {qualified_lead.score}")
                
                stats["comments_processed"] += 1
                
            except Exception as e:
                error_msg = f"Error creating lead: {str(e)}"
                logger.error(error_msg)
                stats["errors"].append(error_msg)
        
        return {
            "success": True,
            "message": "Instagram comments synced successfully",
            "stats": stats
        }
        
    except Exception as e:
        logger.error(f"Error syncing Instagram comments: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Instagram sync failed: {str(e)}"
        )


def create_lead_events(lead_id: int, score: int, event_service: EventService):
    """Background task to create automated events based on lead score"""
    try:
        if score >= 80:
            event_service.create_event(
                lead_id=lead_id,
                event_type="hot_lead_detected",
                metadata={
                    "priority": "high",
                    "action": "immediate_followup",
                    "source": "instagram_auto"
                }
            )
        elif score >= 50:
            event_service.create_event(
                lead_id=lead_id,
                event_type="nurture_started",
                metadata={
                    "priority": "medium",
                    "action": "add_to_campaign",
                    "source": "instagram_auto"
                }
            )
        else:
            event_service.create_event(
                lead_id=lead_id,
                event_type="lead_archived",
                metadata={
                    "priority": "low",
                    "reason": "low_score",
                    "source": "instagram_auto"
                }
            )
    except Exception as e:
        logger.error(f"Error creating lead events: {str(e)}")
