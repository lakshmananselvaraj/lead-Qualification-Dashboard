# Gmail Integration Setup Guide

## Overview
This guide will help you set up Gmail OAuth2 integration to automatically capture leads from emails.

## Prerequisites
- Google Account
- Access to Google Cloud Console
- Gmail account where you'll receive leads

## Step 1: Create Google Cloud Project
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click on the project dropdown (top left, next to "Google Cloud")
3. Click "NEW PROJECT"
4. Enter project details:
   - **Project name**: Lead Generation Agent
   - **Organization**: (Optional) Your organization
5. Click "CREATE"
6. Wait for project creation (takes a few seconds)
7. Select your new project from the dropdown

## Step 2: Enable Gmail API
1. In Google Cloud Console, go to "APIs & Services" → "Library"
   - Or use this direct link: https://console.cloud.google.com/apis/library
2. Search for "Gmail API"
3. Click on "Gmail API" from results
4. Click "ENABLE" button
5. Wait for API to be enabled (takes a few seconds)

## Step 3: Configure OAuth Consent Screen
1. Go to "APIs & Services" → "OAuth consent screen"
   - Or use this link: https://console.cloud.google.com/apis/credentials/consent
2. Select **User Type**:
   - Choose "External" (allows any Google account)
   - Click "CREATE"

3. Fill in **App Information**:
   - **App name**: Lead Generation Agent
   - **User support email**: Your email address
   - **App logo**: (Optional) Upload a logo
   - **Application home page**: http://localhost:8000
   - **Application privacy policy link**: (Optional for testing)
   - **Application terms of service link**: (Optional for testing)

4. **Developer contact information**:
   - Enter your email address

5. Click "SAVE AND CONTINUE"

6. **Scopes** page:
   - Click "ADD OR REMOVE SCOPES"
   - Search and select these scopes:
     - `https://www.googleapis.com/auth/gmail.readonly` (View your email messages and settings)
     - `https://www.googleapis.com/auth/gmail.modify` (View and modify but not delete your email)
   - Click "UPDATE"
   - Click "SAVE AND CONTINUE"

7. **Test users** page (for External apps):
   - Click "ADD USERS"
   - Add your Gmail address (the one you'll use for testing)
   - Click "ADD"
   - Click "SAVE AND CONTINUE"

8. **Summary** page:
   - Review all information
   - Click "BACK TO DASHBOARD"

## Step 4: Create OAuth2 Credentials
1. Go to "APIs & Services" → "Credentials"
   - Or use this link: https://console.cloud.google.com/apis/credentials

2. Click "CREATE CREDENTIALS" → "OAuth client ID"

3. Configure OAuth client:
   - **Application type**: Select "Web application"
   - **Name**: Lead Generation Agent Web Client

4. **Authorized JavaScript origins**:
   - Click "ADD URI"
   - Add: `http://localhost:8000`
   - Click "ADD URI" again
   - Add: `http://127.0.0.1:8000`

5. **Authorized redirect URIs**:
   - Click "ADD URI"
   - Add: `http://localhost:8000/api/gmail/oauth/callback`
   - Click "ADD URI" again
   - Add: `http://127.0.0.1:8000/api/gmail/oauth/callback`

6. Click "CREATE"

7. **Download Credentials**:
   - A popup will show your Client ID and Client Secret
   - **Copy the Client ID** (looks like: 123456789-abcdef.apps.googleusercontent.com)
   - **Copy the Client Secret** (looks like: GOCSPX-abc123def456)
   - ⚠️ **IMPORTANT**: Save these securely, you'll need them in the next step

## Step 5: Configure Environment Variables
1. Open your `.env` file in the project root
2. Update these values:

```env
# Gmail OAuth2 Configuration
GMAIL_ENABLED=true
GMAIL_CLIENT_ID=YOUR_CLIENT_ID_FROM_STEP_4
GMAIL_CLIENT_SECRET=YOUR_CLIENT_SECRET_FROM_STEP_4
GMAIL_MARK_AS_READ=true
```

**Example**:
```env
GMAIL_ENABLED=true
GMAIL_CLIENT_ID=123456789-abc123def456xyz789.apps.googleusercontent.com
GMAIL_CLIENT_SECRET=GOCSPX-abc123def456ghi789jkl012
GMAIL_MARK_AS_READ=true
```

3. Save the `.env` file

## Step 6: Create Database Tables
The Gmail tables should already exist. Verify by running this SQL in your Supabase SQL Editor:

```sql
-- Check if tables exist
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'public' 
AND table_name IN ('gmail_tokens', 'processed_emails');

-- If tables don't exist, create them:
CREATE TABLE IF NOT EXISTS gmail_tokens (
    id SERIAL PRIMARY KEY,
    user_id TEXT UNIQUE NOT NULL,
    access_token TEXT NOT NULL,
    refresh_token TEXT NOT NULL,
    token_expiry TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS processed_emails (
    id SERIAL PRIMARY KEY,
    message_id TEXT UNIQUE NOT NULL,
    processed_at TIMESTAMP DEFAULT NOW()
);

-- Create indexes
CREATE INDEX IF NOT EXISTS idx_gmail_tokens_user_id ON gmail_tokens(user_id);
CREATE INDEX IF NOT EXISTS idx_processed_emails_message_id ON processed_emails(message_id);
```

## Step 7: Restart Backend Server
1. Stop your running backend server (Ctrl+C in terminal)
2. Restart it:
```bash
py -3.11 -m uvicorn app.main:app --reload
```

3. Verify Gmail is enabled in startup logs:
```
INFO:     Gmail Enabled: True
```

## Step 8: Authorize Gmail Access
1. Open your browser and navigate to:
```
http://localhost:8000/api/gmail/oauth/authorize
```

2. You'll be redirected to Google's OAuth consent screen

3. **Sign in** with your Google account (the one you added as a test user)

4. **Grant permissions**:
   - Review the permissions requested
   - Click "Continue" or "Allow"
   - ⚠️ You may see a warning "Google hasn't verified this app" - this is normal for development
   - Click "Advanced" → "Go to Lead Generation Agent (unsafe)" to proceed

5. **Authorization complete**:
   - You'll be redirected to: `http://localhost:8000/api/gmail/oauth/callback`
   - You should see: `{"success": true, "message": "Gmail authorization successful"}`
   - Your tokens are now stored in the database

## Step 9: Test Gmail Sync
Test the integration using curl or your browser:

```bash
# Sync emails from last 24 hours
curl -X POST "http://localhost:8000/api/gmail/sync?hours_back=24"
```

**Expected Response**:
```json
{
  "success": true,
  "emails_processed": 10,
  "leads_created": 3,
  "message": "Gmail sync completed successfully"
}
```

## Step 10: Verify Leads in Dashboard
1. Open your dashboard: http://localhost:3000
2. Look for leads with `source = "email"`
3. Check lead scores and status assignments
4. Verify automated events were created (email, call, meeting)

## How It Works

### Email Processing Flow
1. **Fetch Emails**: Retrieves unread emails from Gmail inbox
2. **Parse Content**: Extracts sender info, subject, body text
3. **Lead Detection**: Identifies emails with lead intent
4. **Contact Extraction**: Extracts name, email, phone, company
5. **LLM Analysis**: Gemini analyzes email for intent and urgency
6. **Score Calculation**: Calculates lead score (0-100)
7. **Lead Creation**: Saves to database with source="email"
8. **Mark as Read**: Optionally marks processed emails as read
9. **Event Creation**: Creates follow-up events for qualified leads

### Lead Intent Detection
Emails are analyzed for:
- **Demo Requests**: "schedule a demo", "book a demo"
- **Pricing Inquiries**: "pricing", "how much", "cost"
- **Partnership Requests**: "partnership", "collaboration"
- **Support Requests**: "help", "support", "issue"
- **General Inquiries**: "information", "learn more"

### Spam Filtering
Automatically filters:
- Marketing emails
- Newsletters
- Automated notifications
- Out-of-office replies

## Best Practices

### Security
- Never commit OAuth credentials to version control
- Keep `.env` file private
- Rotate credentials periodically
- Use environment variables only

### Sync Frequency
- **Manual Sync**: Run as needed
- **Scheduled Sync**: Set up a cron job
  ```bash
  # Every 2 hours
  0 */2 * * * curl -X POST http://localhost:8000/api/gmail/sync?hours_back=3
  ```
- Don't sync too frequently to avoid rate limits

### Token Management
- Access tokens expire after 1 hour
- Refresh tokens are automatically used to get new access tokens
- If authorization fails, re-run Step 8

### Email Management
- Set `GMAIL_MARK_AS_READ=true` to mark processed emails as read
- Set `GMAIL_MARK_AS_READ=false` to keep emails unread
- Processed email IDs are stored to prevent duplicates

## Troubleshooting

### "Gmail not enabled" Error
**Solution**: 
- Set `GMAIL_ENABLED=true` in `.env`
- Restart backend server
- Verify in startup logs

### "OAuth credentials not configured" Error
**Solution**:
- Verify `GMAIL_CLIENT_ID` and `GMAIL_CLIENT_SECRET` are set in `.env`
- Check for typos or extra spaces
- Ensure credentials match those from Google Cloud Console

### "Invalid Client" Error
**Solution**:
- Verify Client ID and Secret are correct
- Check authorized redirect URIs in Google Cloud Console
- Ensure you're using: `http://localhost:8000/api/gmail/oauth/callback`

### "Access Denied" Error
**Solution**:
- Re-authorize by visiting `/api/gmail/oauth/authorize`
- Check that your Gmail account is added as a test user
- Verify required scopes are enabled

### "This app isn't verified" Warning
**Explanation**: Normal for development apps
**Solution**: 
- Click "Advanced" → "Go to Lead Generation Agent (unsafe)"
- For production, submit app for verification with Google

### "Token Expired" Error
**Solution**:
- Tokens are automatically refreshed
- If refresh fails, re-authorize (Step 8)
- Check token_expiry in gmail_tokens table

### "No Emails Found"
**Solution**:
- Verify you have unread emails in your inbox
- Check `hours_back` parameter (default: 24)
- Ensure emails aren't older than requested timeframe
- Check spam filtering isn't too aggressive

### "Gmail API Not Enabled"
**Solution**:
- Go to Google Cloud Console
- Navigate to "APIs & Services" → "Library"
- Search for "Gmail API" and enable it

## API Endpoints

### GET /api/gmail/oauth/authorize
Start OAuth2 authorization flow. Opens browser for user consent.

### GET /api/gmail/oauth/callback
OAuth2 callback endpoint. Receives authorization code and exchanges for tokens.

**Response**:
```json
{
  "success": true,
  "message": "Gmail authorization successful"
}
```

### POST /api/gmail/sync
Sync emails and create leads.

**Query Parameters**:
- `hours_back` (optional, default: 24): How many hours back to fetch emails

**Response**:
```json
{
  "success": true,
  "emails_processed": 15,
  "leads_created": 5,
  "message": "Gmail sync completed successfully"
}
```

### GET /api/gmail/status
Check Gmail integration status.

**Response**:
```json
{
  "gmail_enabled": true,
  "credentials_configured": true,
  "authorized": true,
  "status": "ready"
}
```

## Production Deployment

### App Verification
For production use:
1. Go to OAuth consent screen in Google Cloud Console
2. Click "PUBLISH APP"
3. Submit for verification (may take several days)
4. Provide required documentation

### Publishing Status
- **Testing**: Limited to 100 test users
- **In Production**: Requires verification
- **Verified**: No user limit, no warning screen

### Environment Variables
Update redirect URIs for production:
```env
# Production settings
GMAIL_CLIENT_ID=your_production_client_id
GMAIL_CLIENT_SECRET=your_production_client_secret
```

In Google Cloud Console, add production redirect URI:
```
https://yourdomain.com/api/gmail/oauth/callback
```

## Additional Resources
- [Gmail API Documentation](https://developers.google.com/gmail/api)
- [OAuth 2.0 Documentation](https://developers.google.com/identity/protocols/oauth2)
- [Google Cloud Console](https://console.cloud.google.com/)
- [OAuth Consent Screen](https://support.google.com/cloud/answer/10311615)

## Support
If you encounter issues:
1. Check application logs for detailed error messages
2. Verify all environment variables are set correctly
3. Test OAuth credentials in Google Cloud Console
4. Ensure Gmail API is enabled
5. Check that your account is added as a test user
