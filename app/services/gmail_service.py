import os
import json
import base64
import hashlib
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.core.config import settings
from app.core.logger import logger
from app.db.supabase import get_supabase
from app.utils.retry import retry_with_backoff


class GmailService:
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
    
    def __init__(self):
        self.token_table = "gmail_tokens"
        self.processed_emails_table = "processed_emails"
        self.enabled = settings.GMAIL_ENABLED

    def _get_credentials(self) -> Optional[Credentials]:
        """Get stored credentials from database"""
        try:
            if not self.enabled:
                logger.warning("Gmail integration is disabled")
                return None
                
            supabase = get_supabase()
            result = supabase.table(self.token_table)\
                .select("*")\
                .order("created_at", desc=True)\
                .limit(1)\
                .execute()
            
            if not result.data:
                logger.info("No Gmail credentials found")
                return None
            
            token_data = result.data[0]
            creds = Credentials(
                token=token_data['access_token'],
                refresh_token=token_data.get('refresh_token'),
                token_uri='https://oauth2.googleapis.com/token',
                client_id=settings.GMAIL_CLIENT_ID,
                client_secret=settings.GMAIL_CLIENT_SECRET,
                scopes=self.SCOPES
            )
            
            if creds.expired and creds.refresh_token:
                logger.info("Refreshing expired Gmail token")
                creds.refresh(Request())
                self._save_credentials(creds)
            
            return creds
            
        except Exception as e:
            logger.error(f"Error getting Gmail credentials: {str(e)}")
            return None

    def _save_credentials(self, creds: Credentials, user_id: str = None) -> None:
        """Save credentials to database"""
        try:
            supabase = get_supabase()
            
            # If user_id not provided, get it from the token
            if not user_id:
                try:
                    from googleapiclient.discovery import build
                    service = build('gmail', 'v1', credentials=creds)
                    profile = service.users().getProfile(userId='me').execute()
                    user_id = profile.get('emailAddress', 'default_user')
                except Exception as e:
                    logger.warning(f"Could not get user email, using default: {str(e)}")
                    user_id = 'default_user'
            
            token_data = {
                'user_id': user_id,
                'access_token': creds.token,
                'refresh_token': creds.refresh_token,
                'token_expiry': (creds.expiry.isoformat() if creds.expiry else 
                                (datetime.utcnow() + timedelta(hours=1)).isoformat()),
                'updated_at': datetime.utcnow().isoformat()
            }
            
            # Use upsert to update existing token or insert new one
            supabase.table(self.token_table)\
                .upsert(token_data, on_conflict='user_id')\
                .execute()
            
            logger.info(f"Gmail credentials saved successfully for user: {user_id}")
            
        except Exception as e:
            logger.error(f"Error saving Gmail credentials: {str(e)}")
            raise

    def get_authorization_url(self, redirect_uri: str) -> str:
        """Get OAuth2 authorization URL"""
        try:
            if not self.enabled:
                raise Exception("Gmail integration is disabled")
                
            flow = Flow.from_client_config(
                {
                    "web": {
                        "client_id": settings.GMAIL_CLIENT_ID,
                        "client_secret": settings.GMAIL_CLIENT_SECRET,
                        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                        "token_uri": "https://oauth2.googleapis.com/token",
                        "redirect_uris": [redirect_uri]
                    }
                },
                scopes=self.SCOPES,
                redirect_uri=redirect_uri
            )
            
            auth_url, _ = flow.authorization_url(
                access_type='offline',
                include_granted_scopes='true',
                prompt='consent'
            )
            
            return auth_url
            
        except Exception as e:
            logger.error(f"Error generating authorization URL: {str(e)}")
            raise

    def exchange_code_for_token(self, code: str, redirect_uri: str) -> Dict[str, Any]:
        """Exchange authorization code for access token"""
        try:
            if not self.enabled:
                raise Exception("Gmail integration is disabled")
                
            flow = Flow.from_client_config(
                {
                    "web": {
                        "client_id": settings.GMAIL_CLIENT_ID,
                        "client_secret": settings.GMAIL_CLIENT_SECRET,
                        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                        "token_uri": "https://oauth2.googleapis.com/token",
                        "redirect_uris": [redirect_uri]
                    }
                },
                scopes=self.SCOPES,
                redirect_uri=redirect_uri
            )
            
            flow.fetch_token(code=code)
            creds = flow.credentials
            
            # Get user email from credentials
            try:
                service = build('gmail', 'v1', credentials=creds)
                profile = service.users().getProfile(userId='me').execute()
                user_id = profile.get('emailAddress', 'default_user')
            except Exception as e:
                logger.warning(f"Could not get user email: {str(e)}")
                user_id = 'default_user'
            
            self._save_credentials(creds, user_id=user_id)
            
            return {
                "status": "success",
                "message": "Gmail authorization successful",
                "user_id": user_id
            }
            
        except Exception as e:
            logger.error(f"Error exchanging code for token: {str(e)}")
            raise

    def _is_email_processed(self, email_id: str) -> bool:
        """Check if email has already been processed"""
        try:
            supabase = get_supabase()
            result = supabase.table(self.processed_emails_table)\
                .select("id")\
                .eq("email_id", email_id)\
                .execute()
            
            return len(result.data) > 0
            
        except Exception as e:
            logger.error(f"Error checking processed email: {str(e)}")
            return False

    def _mark_email_processed(self, email_id: str, message_id: str) -> None:
        """Mark email as processed to prevent duplicates"""
        try:
            supabase = get_supabase()
            email_hash = hashlib.sha256(message_id.encode()).hexdigest()
            
            supabase.table(self.processed_emails_table).insert({
                'email_id': email_id,
                'message_id': message_id,
                'email_hash': email_hash,
                'processed_at': datetime.utcnow().isoformat()
            }).execute()
            
        except Exception as e:
            logger.error(f"Error marking email as processed: {str(e)}")

    def _decode_message_part(self, part: Dict[str, Any]) -> str:
        """Decode email message part"""
        try:
            if 'data' in part['body']:
                data = part['body']['data']
                text = base64.urlsafe_b64decode(data).decode('utf-8')
                return text
            return ""
        except Exception as e:
            logger.error(f"Error decoding message part: {str(e)}")
            return ""

    def _extract_email_body(self, payload: Dict[str, Any]) -> str:
        """Extract email body from payload"""
        try:
            body = ""
            
            if 'parts' in payload:
                for part in payload['parts']:
                    if part['mimeType'] == 'text/plain':
                        body += self._decode_message_part(part)
                    elif part['mimeType'] == 'text/html' and not body:
                        body += self._decode_message_part(part)
                    elif 'parts' in part:
                        body += self._extract_email_body(part)
            else:
                body = self._decode_message_part(payload)
            
            return body.strip()
            
        except Exception as e:
            logger.error(f"Error extracting email body: {str(e)}")
            return ""

    def _get_header(self, headers: List[Dict[str, str]], name: str) -> str:
        """Get header value by name"""
        for header in headers:
            if header['name'].lower() == name.lower():
                return header['value']
        return ""

    def _is_spam_or_promotional(self, labels: List[str], subject: str) -> bool:
        """Check if email is spam or promotional"""
        spam_labels = {'SPAM', 'TRASH', 'CATEGORY_PROMOTIONS', 'CATEGORY_SOCIAL', 'CATEGORY_UPDATES'}
        
        if any(label in spam_labels for label in labels):
            return True
        
        promotional_keywords = ['unsubscribe', 'newsletter', 'promotion', 'offer', 'discount', 'deal']
        subject_lower = subject.lower()
        
        if any(keyword in subject_lower for keyword in promotional_keywords):
            return True
        
        return False

    @retry_with_backoff(max_retries=3, initial_delay=2.0, exceptions=(HttpError,))
    async def fetch_new_emails(self, max_results: int = 10) -> List[Dict[str, Any]]:
        """Fetch new unread emails from inbox"""
        try:
            if not self.enabled:
                logger.warning("Gmail integration is disabled")
                return []
                
            creds = self._get_credentials()
            if not creds:
                logger.warning("No valid Gmail credentials available")
                return []
            
            service = build('gmail', 'v1', credentials=creds)
            
            # Fetch unread messages from INBOX only
            results = service.users().messages().list(
                userId='me',
                labelIds=['INBOX'],
                q='is:unread',
                maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            
            if not messages:
                logger.info("No new unread emails found")
                return []
            
            emails = []
            
            for message in messages:
                try:
                    msg = service.users().messages().get(
                        userId='me',
                        id=message['id'],
                        format='full'
                    ).execute()
                    
                    # Check if already processed
                    message_id = msg['id']
                    if self._is_email_processed(message_id):
                        logger.info(f"Email {message_id} already processed, skipping")
                        continue
                    
                    headers = msg['payload']['headers']
                    subject = self._get_header(headers, 'Subject')
                    sender = self._get_header(headers, 'From')
                    date = self._get_header(headers, 'Date')
                    
                    # Skip spam/promotional emails
                    labels = msg.get('labelIds', [])
                    if self._is_spam_or_promotional(labels, subject):
                        logger.info(f"Skipping spam/promotional email: {subject}")
                        self._mark_email_processed(message_id, msg['id'])
                        continue
                    
                    # Extract email address and name
                    sender_email = sender
                    sender_name = None
                    if '<' in sender and '>' in sender:
                        sender_name = sender.split('<')[0].strip().strip('"')
                        sender_email = sender.split('<')[1].split('>')[0].strip()
                    
                    body = self._extract_email_body(msg['payload'])
                    
                    if not body or len(body) < 10:
                        logger.info(f"Email body too short or empty, skipping: {subject}")
                        self._mark_email_processed(message_id, msg['id'])
                        continue
                    
                    email_data = {
                        'message_id': message_id,
                        'sender_email': sender_email,
                        'sender_name': sender_name,
                        'subject': subject,
                        'body': body,
                        'date': date,
                        'labels': labels
                    }
                    
                    emails.append(email_data)
                    self._mark_email_processed(message_id, msg['id'])
                    
                    # Mark as read (optional - can be configurable)
                    if settings.GMAIL_MARK_AS_READ:
                        service.users().messages().modify(
                            userId='me',
                            id=message_id,
                            body={'removeLabelIds': ['UNREAD']}
                        ).execute()
                    
                except HttpError as e:
                    logger.error(f"Error fetching message {message['id']}: {str(e)}")
                    continue
                except Exception as e:
                    logger.error(f"Unexpected error processing message {message['id']}: {str(e)}")
                    continue
            
            logger.info(f"Fetched {len(emails)} new emails from Gmail")
            return emails
            
        except HttpError as e:
            logger.error(f"Gmail API error: {str(e)}")
            return []
        except Exception as e:
            logger.error(f"Error fetching emails: {str(e)}")
            return []

    def get_sync_status(self) -> Dict[str, Any]:
        """Get Gmail sync status"""
        try:
            creds = self._get_credentials()
            
            supabase = get_supabase()
            result = supabase.table(self.processed_emails_table)\
                .select("*")\
                .order("processed_at", desc=True)\
                .limit(1)\
                .execute()
            
            last_sync = None
            if result.data:
                last_sync = result.data[0]['processed_at']
            
            return {
                'enabled': self.enabled,
                'authorized': creds is not None,
                'last_sync': last_sync,
                'status': 'active' if creds else 'not_authorized'
            }
            
        except Exception as e:
            logger.error(f"Error getting sync status: {str(e)}")
            return {
                'enabled': self.enabled,
                'authorized': False,
                'last_sync': None,
                'status': 'error'
            }

