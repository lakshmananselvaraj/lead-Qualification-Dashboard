from typing import Dict, Any, List
from datetime import datetime
from app.db.supabase import get_supabase
from app.db.models import LeadEvent
from app.core.logger import logger


class EventService:
    def __init__(self):
        self.table_name = "lead_events"

    async def create_event(
        self, 
        lead_id: str, 
        event_type: str, 
        metadata: Dict[str, Any] = None
    ) -> LeadEvent:
        try:
            supabase = get_supabase()
            
            event = LeadEvent(
                lead_id=lead_id,
                event_type=event_type,
                metadata=metadata or {},
                created_at=datetime.utcnow()
            )
            
            result = supabase.table(self.table_name).insert(event.to_dict()).execute()
            
            if result.data:
                event.id = result.data[0]["id"]
                logger.info(f"Event created: {event_type} for lead {lead_id}")
                return event
            
            raise Exception("Failed to create event")
            
        except Exception as e:
            logger.error(f"Error creating event: {str(e)}")
            raise

    async def create_multiple_events(
        self, 
        lead_id: str, 
        events: List[Dict[str, Any]]
    ) -> List[LeadEvent]:
        try:
            created_events = []
            for event_data in events:
                event = await self.create_event(
                    lead_id=lead_id,
                    event_type=event_data.get("event_type"),
                    metadata=event_data.get("metadata", {})
                )
                created_events.append(event)
            
            return created_events
            
        except Exception as e:
            logger.error(f"Error creating multiple events: {str(e)}")
            raise

    async def get_lead_events(self, lead_id: str) -> List[LeadEvent]:
        try:
            supabase = get_supabase()
            
            result = supabase.table(self.table_name)\
                .select("*")\
                .eq("lead_id", lead_id)\
                .order("created_at", desc=True)\
                .execute()
            
            events = []
            if result.data:
                for row in result.data:
                    event = LeadEvent(
                        id=row["id"],
                        lead_id=row["lead_id"],
                        event_type=row["event_type"],
                        metadata=row["metadata"],
                        created_at=row["created_at"]
                    )
                    events.append(event)
            
            return events
            
        except Exception as e:
            logger.error(f"Error getting lead events: {str(e)}")
            return []

