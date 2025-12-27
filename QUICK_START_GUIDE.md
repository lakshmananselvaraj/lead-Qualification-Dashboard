# Quick Start Guide - Gmail & Instagram Integration

This guide provides step-by-step instructions for configuring both Gmail and Instagram integrations for your Lead Generation Agent.

## Table of Contents
- [Gmail Setup (30-45 minutes)](#gmail-setup)
- [Instagram Setup (15-30 minutes)](#instagram-setup)
- [Testing Both Integrations](#testing-both-integrations)

---

## Gmail Setup

### Step 1: Create Google Cloud Project (5 min)
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click project dropdown → "NEW PROJECT"
3. Name: **Lead Generation Agent**
4. Click "CREATE" and select your project

### Step 2: Enable Gmail API (2 min)
1. Go to "APIs & Services" → "Library"
2. Search "Gmail API"
3. Click "ENABLE"

### Step 3: Configure OAuth Consent Screen (10 min)
1. Go to "APIs & Services" → "OAuth consent screen"
2. Select "External" → Click "CREATE"
3. Fill in:
   - **App name**: Lead Generation Agent
   - **User support email**: Your email
   - **Developer contact**: Your email
4. Click "SAVE AND CONTINUE"

5. **Add Scopes**:
   - Click "ADD OR REMOVE SCOPES"
   - Select:
     - `https://www.googleapis.com/auth/gmail.readonly`
     - `https://www.googleapis.com/auth/gmail.modify`
   - Click "UPDATE" → "SAVE AND CONTINUE"

6. **Add Test Users**:
   - Click "ADD USERS"
   - Add your Gmail address
   - Click "SAVE AND CONTINUE"

### Step 4: Create OAuth2 Credentials (5 min)
1. Go to "APIs & Services" → "Credentials"
2. Click "CREATE CREDENTIALS" → "OAuth client ID"
3. Select "Web application"
4. Name: **Lead Generation Agent Web Client**

5. **Authorized JavaScript origins**:
   - Add: `http://localhost:8000`
   - Add: `http://127.0.0.1:8000`

6. **Authorized redirect URIs**:
   - Add: `http://localhost:8000/api/gmail/oauth/callback`
   - Add: `http://127.0.0.1:8000/api/gmail/oauth/callback`

7. Click "CREATE"
8. **COPY** Client ID and Client Secret (save them securely!)

### Step 5: Update .env File (2 min)
Open `.env` and update:
```env
GMAIL_ENABLED=true
GMAIL_CLIENT_ID=YOUR_CLIENT_ID_HERE
GMAIL_CLIENT_SECRET=YOUR_CLIENT_SECRET_HERE
GMAIL_MARK_AS_READ=true
```

### Step 6: Verify Database Tables (2 min)
Run in Supabase SQL Editor:
```sql
SELECT table_name FROM information_schema.tables 
WHERE table_schema = 'public' 
AND table_name IN ('gmail_tokens', 'processed_emails');
```

If tables don't exist, create them:
```sql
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

CREATE INDEX IF NOT EXISTS idx_gmail_tokens_user_id ON gmail_tokens(user_id);
CREATE INDEX IF NOT EXISTS idx_processed_emails_message_id ON processed_emails(message_id);
```

### Step 7: Restart Backend (1 min)
```bash
# Stop current server (Ctrl+C)
py -3.11 -m uvicorn app.main:app --reload
```

### Step 8: Authorize Gmail Access (5 min)
1. Open browser: http://localhost:8000/api/gmail/oauth/authorize
2. Sign in with your Google account
3. Click "Advanced" → "Go to Lead Generation Agent (unsafe)"
4. Click "Continue" or "Allow"
5. You should see: `{"success": true, "message": "Gmail authorization successful"}`

### Step 9: Test Gmail Sync (2 min)
```bash
curl -X POST "http://localhost:8000/api/gmail/sync?hours_back=24"
```

Expected:
```json
{
  "success": true,
  "emails_processed": 10,
  "leads_created": 3
}
```

### Step 10: Verify in Dashboard (2 min)
1. Open http://localhost:3000
2. Look for leads with source="email"

✅ **Gmail Setup Complete!**

---

## Instagram Setup

### Step 1: Create Facebook Developer Account (5 min)
1. Go to [Facebook Developers](https://developers.facebook.com/)
2. Click "Get Started"
3. Log in with Facebook
4. Complete registration

### Step 2: Create Facebook App (5 min)
1. Go to [My Apps](https://developers.facebook.com/apps)
2. Click "Create App"
3. Select "Business" type
4. Fill in:
   - **App Name**: Lead Generation Agent
   - **Contact Email**: Your email
5. Click "Create App"

### Step 3: Add Instagram Graph API (2 min)
1. In app dashboard, find "Instagram Graph API"
2. Click "Set Up"

### Step 4: Get Instagram Business Account ID (5 min)

**Option A - Using Graph API Explorer**:
1. Go to [Graph API Explorer](https://developers.facebook.com/tools/explorer/)
2. Select your app
3. Get page ID:
   ```
   GET /me/accounts
   ```
4. Use page ID to get Instagram account:
   ```
   GET /{PAGE_ID}?fields=instagram_business_account
   ```
5. Copy the `instagram_business_account.id`

**Option B - From Business Suite**:
1. Go to [Facebook Business Suite](https://business.facebook.com/)
2. Settings → Instagram accounts
3. Copy the Instagram Business Account ID

### Step 5: Generate Access Token (10 min)

#### For Testing (1 hour token):
1. Go to [Graph API Explorer](https://developers.facebook.com/tools/explorer/)
2. Select your app
3. Click "Generate Access Token"
4. Grant permissions:
   - `instagram_basic`
   - `instagram_manage_comments`
   - `instagram_manage_insights`
   - `pages_read_engagement`
   - `pages_show_list`
5. Copy token

#### For Production (Long-lived token - recommended):
1. Get short-lived token (above)
2. Exchange for long-lived token:
```bash
curl -X GET "https://graph.facebook.com/v21.0/oauth/access_token?grant_type=fb_exchange_token&client_id=YOUR_APP_ID&client_secret=YOUR_APP_SECRET&fb_exchange_token=SHORT_LIVED_TOKEN"
```
3. Get Page Token (never expires):
```bash
curl -X GET "https://graph.facebook.com/v21.0/me/accounts?access_token=LONG_LIVED_USER_TOKEN"
```

### Step 6: Update .env File (2 min)
Open `.env` and update:
```env
INSTAGRAM_ENABLED=true
INSTAGRAM_ACCESS_TOKEN=YOUR_ACCESS_TOKEN_HERE
INSTAGRAM_USER_ID=YOUR_INSTAGRAM_BUSINESS_ID_HERE
```

### Step 7: Create Database Table (2 min)
Run in Supabase SQL Editor:
```sql
CREATE TABLE IF NOT EXISTS processed_instagram_comments (
    id SERIAL PRIMARY KEY,
    comment_hash TEXT UNIQUE NOT NULL,
    comment_id TEXT NOT NULL,
    processed_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_processed_instagram_comments_hash 
    ON processed_instagram_comments(comment_hash);

CREATE INDEX IF NOT EXISTS idx_processed_instagram_comments_id 
    ON processed_instagram_comments(comment_id);
```

### Step 8: Restart Backend (1 min)
```bash
# Stop current server (Ctrl+C)
py -3.11 -m uvicorn app.main:app --reload
```

### Step 9: Test Instagram Integration (2 min)

Check status:
```bash
curl http://localhost:8000/api/instagram/status
```

Expected:
```json
{
  "instagram_enabled": true,
  "access_token_configured": true,
  "status": "ready"
}
```

Sync comments:
```bash
curl -X POST "http://localhost:8000/api/instagram/sync?hours_back=24"
```

Expected:
```json
{
  "success": true,
  "leads_processed": 10,
  "leads_created": 5
}
```

### Step 10: Verify in Dashboard (2 min)
1. Open http://localhost:3000
2. Look for leads with source="instagram"

✅ **Instagram Setup Complete!**

---

## Testing Both Integrations

### Check All Statuses
```bash
# Gmail
curl http://localhost:8000/api/gmail/status

# Instagram
curl http://localhost:8000/api/instagram/status
```

### Sync Both Sources
```bash
# Gmail (every 2 hours)
curl -X POST "http://localhost:8000/api/gmail/sync?hours_back=3"

# Instagram (every 4 hours)
curl -X POST "http://localhost:8000/api/instagram/sync?hours_back=6"
```

### View All Leads
1. Open dashboard: http://localhost:3000
2. Filter by source:
   - Form submissions: source="form"
   - Email leads: source="email"
   - Instagram leads: source="instagram"

### Check Lead Details
- Click any lead to view:
  - Contact information
  - Lead score (0-100)
  - Status (hot/warm/cold)
  - Intent analysis
  - Raw message
  - Automated events

---

## Schedule Automatic Syncs

### Using Windows Task Scheduler

**Gmail Sync (Every 2 hours)**:
1. Open Task Scheduler
2. Create Basic Task
3. Name: "Gmail Lead Sync"
4. Trigger: Daily, repeat every 2 hours
5. Action: Start a program
6. Program: `powershell.exe`
7. Arguments: `-Command "curl -X POST http://localhost:8000/api/gmail/sync?hours_back=3"`

**Instagram Sync (Every 4 hours)**:
1. Create another task
2. Name: "Instagram Lead Sync"
3. Trigger: Daily, repeat every 4 hours
4. Action: Start a program
5. Program: `powershell.exe`
6. Arguments: `-Command "curl -X POST http://localhost:8000/api/instagram/sync?hours_back=6"`

---

## Troubleshooting

### Gmail Issues

**"OAuth credentials not configured"**
- Check `GMAIL_CLIENT_ID` and `GMAIL_CLIENT_SECRET` in `.env`
- Restart backend server

**"This app isn't verified"**
- Normal for development
- Click "Advanced" → "Go to... (unsafe)"

**"Token expired"**
- Re-authorize: http://localhost:8000/api/gmail/oauth/authorize

### Instagram Issues

**"Invalid Access Token"**
- Token expired (short-lived = 1 hour)
- Generate new long-lived token

**"Instagram Business Account Not Found"**
- Verify account is Business/Creator type
- Check `INSTAGRAM_USER_ID` in `.env`

**"No comments found"**
- Check `hours_back` parameter
- Verify posts have comments

### Both Integrations

**Backend won't start**
```bash
# Check for errors
py -3.11 -m uvicorn app.main:app --reload
```

**Database connection error**
- Verify Supabase credentials in `.env`
- Check internet connection

**No leads created**
- Check backend logs
- Verify LLM is enabled: `LLM_ENABLED=true`
- Check Gemini API key: `GEMINI_API_KEY`

---

## What's Next?

### Monitor Leads
- Check dashboard regularly
- Review lead scores
- Follow up with hot leads

### Automated Events
System creates events automatically:
- **Hot leads** (80-100): Email + Call + Meeting
- **Warm leads** (60-79): Email + Call
- **Cold leads** (0-59): Email only

### Adjust Settings
Fine-tune in `.env`:
```env
# Mark emails as read after processing
GMAIL_MARK_AS_READ=true

# LLM temperature (0.0 = precise, 1.0 = creative)
LLM_TEMPERATURE=0.3

# Enable rate limiting
RATE_LIMIT_ENABLED=true
```

---

## Complete .env Example

```env
# Supabase
SUPABASE_URL=https://sadzkabinszilkxupkat.supabase.co
SUPABASE_KEY=your_supabase_key
SUPABASE_SERVICE_KEY=your_service_key

# LLM
LLM_PROVIDER=gemini
GEMINI_API_KEY=AIzaSyCNIohZFvx7VVLgV0wHYcVnKNNZA2duHFk
GEMINI_MODEL=gemini-2.5-flash
LLM_ENABLED=true

# Gmail
GMAIL_ENABLED=true
GMAIL_CLIENT_ID=123456-abc123.apps.googleusercontent.com
GMAIL_CLIENT_SECRET=GOCSPX-abc123def456
GMAIL_MARK_AS_READ=true

# Instagram
INSTAGRAM_ENABLED=true
INSTAGRAM_ACCESS_TOKEN=your_long_lived_token
INSTAGRAM_USER_ID=your_instagram_business_id

# Security
JWT_SECRET_KEY=your-secret-key-here

# Other
ENVIRONMENT=development
LOG_LEVEL=INFO
RATE_LIMIT_ENABLED=true
```

---

## Summary

### Time Investment
- **Gmail Setup**: 30-45 minutes (one-time)
- **Instagram Setup**: 15-30 minutes (one-time)
- **Total**: ~1 hour for both

### What You Get
- ✅ Automated lead capture from Gmail
- ✅ Automated lead capture from Instagram comments
- ✅ AI-powered lead qualification
- ✅ Automatic lead scoring (0-100)
- ✅ Status classification (hot/warm/cold)
- ✅ Automated follow-up events
- ✅ Unified dashboard for all leads

### Next Steps
1. Complete Gmail setup (Steps 1-10)
2. Complete Instagram setup (Steps 1-10)
3. Test both integrations
4. Set up automatic syncs
5. Monitor dashboard for new leads
6. Follow up with qualified leads

---

## Additional Documentation
- **Gmail Details**: [GMAIL_SETUP.md](GMAIL_SETUP.md)
- **Instagram Details**: [INSTAGRAM_SETUP.md](INSTAGRAM_SETUP.md)
- **Instagram Implementation**: [INSTAGRAM_INTEGRATION.md](INSTAGRAM_INTEGRATION.md)

## Support
For issues or questions:
1. Check application logs
2. Review troubleshooting sections
3. Verify all environment variables
4. Ensure database tables exist
