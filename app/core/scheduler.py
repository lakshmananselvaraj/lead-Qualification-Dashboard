"""
Background Scheduler for Automated Email Syncing
Runs periodic tasks while FastAPI server is running
"""

import asyncio
from datetime import datetime
from typing import Optional

from app.core.logger import logger
from app.core.config import settings
from app.services.gmail_service import GmailService
from app.agents.lead_qualification_agent import LeadQualificationAgent
from app.db.schemas import LeadEmailInput
from app.services.event_service import EventService
from app.db.supabase import get_supabase


class BackgroundScheduler:
    """Background task scheduler for automated operations"""
    
    def __init__(self):
        self.gmail_service = GmailService()
        self.agent = LeadQualificationAgent()
        self.event_service = EventService()
        self.running = False
        self.task: Optional[asyncio.Task] = None
        
        # Configuration from settings
        self.gmail_sync_interval = settings.GMAIL_SYNC_INTERVAL
        self.max_emails_per_sync = 10
    
    async def start(self):
        """Start the background scheduler"""
        if self.running:
            logger.warning("Background scheduler already running")
            return
        
        self.running = True
        self.task = asyncio.create_task(self._run_scheduler())
        logger.info("✅ Background scheduler started")
        logger.info(f"   Gmail sync interval: {self.gmail_sync_interval} seconds")
    
    async def stop(self):
        """Stop the background scheduler"""
        self.running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        logger.info("🛑 Background scheduler stopped")
    
    async def _run_scheduler(self):
        """Main scheduler loop"""
        logger.info("🔄 Background scheduler loop started")
        
        while self.running:
            try:
                # Gmail sync task
                if settings.GMAIL_ENABLED:
                    await self._sync_gmail_emails()
                
                # Wait for next interval
                await asyncio.sleep(self.gmail_sync_interval)
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in scheduler loop: {str(e)}")
                await asyncio.sleep(60)  # Wait 1 minute on error
    
    async def _sync_gmail_emails(self):
        """Sync Gmail emails and create leads"""
        try:
            logger.info("📧 Starting automated Gmail sync...")
            
            # Fetch new emails
            emails = await self.gmail_service.fetch_new_emails(
                max_results=self.max_emails_per_sync
            )
            
            if not emails:
                logger.info("   No new emails to process")
                return
            
            logger.info(f"   Found {len(emails)} new emails")
            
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
                    
                    lead = await self.agent.qualify_email_lead(email_input)
                    
                    # Add email subject and source
                    lead_dict = lead.to_dict()
                    lead_dict['email_subject'] = email_data['subject']
                    lead_dict['source'] = 'email'
                    
                    # Save to database
                    supabase = get_supabase()
                    result = supabase.table("lead_scores").insert(lead_dict).execute()
                    
                    if result.data:
                        lead.id = result.data[0]["id"]
                        leads_created += 1
                        
                        # Create event
                        await self.event_service.create_event(
                            lead_id=lead.id,
                            event_type="email_received",
                            metadata={
                                "subject": email_data['subject'],
                                "sender": email_data['sender_email'],
                                "automated": True
                            }
                        )
                        
                        logger.info(f"   ✅ Lead created: {lead.id} - {email_data['sender_email']} (Score: {lead.score})")
                    
                except Exception as e:
                    logger.error(f"   ❌ Error processing email from {email_data['sender_email']}: {str(e)}")
                    errors.append({
                        'email': email_data['sender_email'],
                        'error': str(e)
                    })
            
            logger.info(f"✅ Gmail sync completed: {leads_created} leads created from {len(emails)} emails")
            
            if errors:
                logger.warning(f"   {len(errors)} emails had errors")
        
        except Exception as e:
            logger.error(f"❌ Error in automated Gmail sync: {str(e)}")


# Global scheduler instance
scheduler = BackgroundScheduler()
