"""
Instagram Service - Capture leads from Instagram comments
Requires: Instagram Graph API access
"""
import os
import hashlib
import requests
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from app.core.config import settings
from app.core.logger import logger
from app.db.supabase import get_supabase
from app.utils.retry import retry_with_backoff


class InstagramService:
    def __init__(self):
        self.access_token = settings.INSTAGRAM_ACCESS_TOKEN
        self.base_url = "https://graph.instagram.com"
        self.supabase = get_supabase()
    
    @retry_with_backoff(max_retries=3)
    def get_instagram_user_id(self) -> str:
        """Get the Instagram Business Account ID"""
        try:
            response = requests.get(
                f"{self.base_url}/me",
                params={
                    "fields": "id,username",
                    "access_token": self.access_token
                }
            )
            response.raise_for_status()
            data = response.json()
            logger.info(f"Connected to Instagram account: {data.get('username')}")
            return data["id"]
        except Exception as e:
            logger.error(f"Error getting Instagram user ID: {str(e)}")
            raise
    
    @retry_with_backoff(max_retries=3)
    def fetch_recent_media(self, user_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Fetch recent Instagram posts"""
        try:
            response = requests.get(
                f"{self.base_url}/{user_id}/media",
                params={
                    "fields": "id,caption,timestamp,media_type,permalink",
                    "limit": limit,
                    "access_token": self.access_token
                }
            )
            response.raise_for_status()
            data = response.json()
            return data.get("data", [])
        except Exception as e:
            logger.error(f"Error fetching Instagram media: {str(e)}")
            return []
    
    @retry_with_backoff(max_retries=3)
    def fetch_media_comments(self, media_id: str) -> List[Dict[str, Any]]:
        """Fetch comments on a specific post"""
        try:
            response = requests.get(
                f"{self.base_url}/{media_id}/comments",
                params={
                    "fields": "id,text,username,timestamp,from",
                    "access_token": self.access_token
                }
            )
            response.raise_for_status()
            data = response.json()
            return data.get("data", [])
        except Exception as e:
            logger.error(f"Error fetching comments for media {media_id}: {str(e)}")
            return []
    
    def _is_lead_intent_comment(self, comment_text: str) -> bool:
        """
        Check if comment shows lead intent based on keywords
        """
        lead_keywords = [
            "interested", "price", "cost", "quote", "how much",
            "contact", "email", "dm", "info", "details",
            "demo", "trial", "buy", "purchase", "inquiry",
            "need", "want", "looking for", "book", "schedule"
        ]
        
        text_lower = comment_text.lower()
        return any(keyword in text_lower for keyword in lead_keywords)
    
    def _is_spam_comment(self, comment_text: str) -> bool:
        """Filter out spam comments"""
        spam_indicators = [
            "follow back", "f4f", "like4like", "check my profile",
            "dm for shoutout", "buy followers", "🔥🔥🔥",
            "💯💯💯", "check bio", "link in bio"
        ]
        
        text_lower = comment_text.lower()
        return any(indicator in text_lower for indicator in spam_indicators)
    
    def _comment_hash(self, comment_id: str) -> str:
        """Generate hash for comment deduplication"""
        return hashlib.sha256(comment_id.encode()).hexdigest()
    
    def _is_comment_processed(self, comment_hash: str) -> bool:
        """Check if comment has already been processed"""
        try:
            result = self.supabase.table("processed_instagram_comments")\
                .select("id")\
                .eq("comment_hash", comment_hash)\
                .execute()
            return len(result.data) > 0
        except Exception as e:
            logger.error(f"Error checking processed comment: {str(e)}")
            return False
    
    def _mark_comment_processed(self, comment_hash: str):
        """Mark comment as processed"""
        try:
            self.supabase.table("processed_instagram_comments").insert({
                "comment_hash": comment_hash,
                "processed_at": datetime.utcnow().isoformat()
            }).execute()
        except Exception as e:
            logger.error(f"Error marking comment as processed: {str(e)}")
    
    def _extract_contact_info(self, comment_text: str, username: str) -> Dict[str, Any]:
        """Extract potential contact information from comment"""
        import re
        
        # Extract email if present
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, comment_text)
        
        # Extract phone if present
        phone_pattern = r'\b\d{10,15}\b'
        phones = re.findall(phone_pattern, comment_text)
        
        return {
            "username": username,
            "email": emails[0] if emails else None,
            "phone": phones[0] if phones else None,
            "comment": comment_text
        }
    
    def fetch_and_process_comments(self, hours_back: int = 24) -> Dict[str, Any]:
        """
        Fetch recent comments and extract leads
        Returns: {processed: int, leads_found: int, errors: int}
        """
        try:
            logger.info("Starting Instagram comments sync...")
            
            # Get Instagram user ID
            user_id = self.get_instagram_user_id()
            
            # Fetch recent media
            media_posts = self.fetch_recent_media(user_id, limit=20)
            logger.info(f"Found {len(media_posts)} recent posts")
            
            stats = {
                "processed": 0,
                "leads_found": 0,
                "errors": 0,
                "spam_filtered": 0
            }
            
            cutoff_time = datetime.utcnow() - timedelta(hours=hours_back)
            
            for media in media_posts:
                media_id = media["id"]
                media_timestamp = datetime.fromisoformat(media["timestamp"].replace("Z", "+00:00"))
                
                # Skip old posts
                if media_timestamp < cutoff_time:
                    continue
                
                # Fetch comments for this post
                comments = self.fetch_media_comments(media_id)
                logger.info(f"Processing {len(comments)} comments on post {media_id}")
                
                for comment in comments:
                    try:
                        comment_id = comment["id"]
                        comment_text = comment.get("text", "")
                        username = comment.get("username", "unknown")
                        
                        # Generate hash for deduplication
                        comment_hash = self._comment_hash(comment_id)
                        
                        # Skip if already processed
                        if self._is_comment_processed(comment_hash):
                            stats["processed"] += 1
                            continue
                        
                        # Filter spam
                        if self._is_spam_comment(comment_text):
                            stats["spam_filtered"] += 1
                            self._mark_comment_processed(comment_hash)
                            continue
                        
                        # Check for lead intent
                        if self._is_lead_intent_comment(comment_text):
                            contact_info = self._extract_contact_info(comment_text, username)
                            
                            lead_data = {
                                "source": "instagram",
                                "name": username,
                                "email": contact_info.get("email"),
                                "phone": contact_info.get("phone"),
                                "raw_message": comment_text,
                                "email_subject": f"Instagram comment on post: {media.get('caption', '')[:50]}...",
                                "company": None,
                                "score": 50,  # Default score, will be updated by agent
                                "status": "new",
                                "created_at": datetime.utcnow().isoformat()
                            }
                            
                            stats["leads_found"] += 1
                            logger.info(f"Found lead from Instagram: @{username}")
                            
                            yield lead_data
                        
                        # Mark as processed
                        self._mark_comment_processed(comment_hash)
                        stats["processed"] += 1
                        
                    except Exception as e:
                        logger.error(f"Error processing comment: {str(e)}")
                        stats["errors"] += 1
            
            logger.info(f"Instagram sync complete: {stats}")
            return stats
            
        except Exception as e:
            logger.error(f"Error in Instagram comments sync: {str(e)}")
            raise
