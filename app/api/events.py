from fastapi import APIRouter, HTTPException, status
from typing import List
from app.services.event_service import EventService
from app.db.schemas import LeadEventResponse
from app.core.logger import logger

router = APIRouter()
event_service = EventService()


@router.get("/{lead_id}", response_model=List[LeadEventResponse])
async def get_lead_events(lead_id: str):
    """
    Get all events for a specific lead
    """
    try:
        events = await event_service.get_lead_events(lead_id)
        
        return [
            LeadEventResponse(
                id=event.id,
                lead_id=event.lead_id,
                event_type=event.event_type,
                metadata=event.metadata,
                created_at=event.created_at
            )
            for event in events
        ]
        
    except Exception as e:
        logger.error(f"Error retrieving lead events: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve events: {str(e)}"
        )

