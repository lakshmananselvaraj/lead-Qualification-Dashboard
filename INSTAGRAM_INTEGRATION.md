# Instagram Integration - Implementation Summary

## ✅ Completed Tasks

### 1. Instagram Service Layer
**File**: `app/services/instagram_service.py`
- Instagram Graph API integration
- Comment fetching from recent posts
- Lead intent detection with keywords
- Spam filtering
- Email/phone extraction
- Comment deduplication using SHA256 hashing
- Retry logic with exponential backoff

**Key Features**:
- Fetches comments from last N hours
- Filters spam (follow4follow, check my profile, etc.)
- Detects lead intent (interested, price, quote, demo, etc.)
- Stores processed comment hashes to avoid duplicates
- Extracts contact info from comment text

### 2. Instagram API Endpoints
**File**: `app/api/instagram.py`
- `GET /api/instagram/status` - Check configuration
- `POST /api/instagram/sync` - Process comments and create leads
- Background task for automated event creation
- Rate limiting protection

### 3. Lead Qualification
**File**: `app/agents/lead_qualification_agent.py`
- Added `qualify_instagram_lead()` method
- LLM analysis of comment text
- Score calculation with intent boost
- Status classification (hot/warm/cold)
- Confidence scoring

### 4. Application Configuration
**File**: `app/main.py`
- Registered Instagram router
- Added Instagram enabled status to startup logs

**File**: `app/core/config.py`
- Added `INSTAGRAM_ENABLED` flag
- Added `INSTAGRAM_ACCESS_TOKEN` setting
- Added `INSTAGRAM_USER_ID` setting

**File**: `.env`
- Added Instagram configuration section
- Set INSTAGRAM_ENABLED=false (until user configures)

### 5. Documentation
**File**: `INSTAGRAM_SETUP.md`
- Complete setup guide with 9 steps
- Facebook Developer account setup
- App creation instructions
- Access token generation (3 options)
- Database table creation SQL
- Testing procedures
- Troubleshooting guide
- API endpoint documentation

## 📋 User Action Required

### 1. Create Facebook Developer App
Follow steps 1-4 in `INSTAGRAM_SETUP.md`:
1. Create Facebook Developer account
2. Create a Facebook app
3. Add Instagram Graph API product
4. Get Instagram Business Account ID

### 2. Generate Access Token
Follow step 5 in `INSTAGRAM_SETUP.md`:
- **For Testing**: Use short-lived token (1 hour)
- **For Production**: Use long-lived token (60 days) or page token (never expires)

Required Permissions:
- `instagram_basic`
- `instagram_manage_comments`
- `instagram_manage_insights`
- `pages_read_engagement`
- `pages_show_list`

### 3. Update Environment Variables
Edit `.env` file:
```env
INSTAGRAM_ENABLED=true
INSTAGRAM_ACCESS_TOKEN=your_actual_token_here
INSTAGRAM_USER_ID=your_instagram_business_id_here
```

### 4. Create Database Table
Run this SQL in Supabase SQL Editor:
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

### 5. Restart Backend
```bash
cd "D:\Jaii's\Lead Generation Agent"
python -m app.main
```

### 6. Test Integration
```bash
# Check status
curl http://localhost:8000/api/instagram/status

# Sync comments from last 24 hours
curl -X POST http://localhost:8000/api/instagram/sync?hours_back=24
```

## 🎯 How It Works

### Lead Detection Flow
1. **Fetch Comments**: Retrieves comments from recent Instagram posts
2. **Intent Detection**: Checks for keywords like "interested", "price", "quote", "demo"
3. **Spam Filter**: Removes spam comments (follow4follow, etc.)
4. **Deduplication**: Checks if comment already processed using hash
5. **Contact Extraction**: Looks for emails and phone numbers in comment text
6. **LLM Analysis**: Gemini analyzes comment for intent, urgency, buying signals
7. **Score Calculation**: Base score + intent boost + urgency factors
8. **Lead Creation**: Saves to database with source="instagram"
9. **Event Creation**: Automatically creates follow-up events for qualified leads

### Lead Intent Keywords
- **Interest**: interested, interest, tell me more
- **Pricing**: price, cost, how much, pricing, quote
- **Contact**: contact, email, dm, reach out, get in touch
- **Demo**: demo, trial, try, test
- **Needs**: need, want, looking for

### Spam Filters
- follow back, f4f, follow4follow
- check my profile, check out my page
- buy followers, gain followers
- Excessive emojis (>3 in a row)

### Lead Scoring
- Base score: 50 points
- Intent boost:
  - Demo request: +20 points
  - Pricing inquiry: +15 points
  - Partnership: +10 points
  - General inquiry: +5 points
- Final classification:
  - 80-100: Hot lead
  - 60-79: Warm lead
  - 0-59: Cold lead

## 📊 Expected Results

### API Response Example
```json
{
  "success": true,
  "leads_processed": 10,
  "leads_created": 5,
  "message": "Instagram comments processed successfully"
}
```

### Lead Example in Database
```json
{
  "name": "@instagram_user",
  "email": "user@email.com",
  "source": "instagram",
  "raw_message": "I'm interested! Can you send me pricing?",
  "email_subject": "Instagram comment on post: Check out our new feature!",
  "score": 85,
  "status": "hot",
  "llm_confidence": 85,
  "intent_analysis": {
    "intent": "pricing_inquiry",
    "urgency": "high",
    "buying_signals": ["interested", "pricing"]
  }
}
```

## 🔧 Architecture

### Files Modified/Created
```
app/
  services/
    instagram_service.py       [CREATED] - Instagram Graph API integration
  api/
    instagram.py                [CREATED] - API endpoints
  agents/
    lead_qualification_agent.py [MODIFIED] - Added qualify_instagram_lead()
  core/
    config.py                   [MODIFIED] - Added Instagram settings
  main.py                       [MODIFIED] - Registered Instagram router

.env                            [MODIFIED] - Added Instagram config
INSTAGRAM_SETUP.md              [CREATED] - Complete setup guide
```

### Database Schema
```
processed_instagram_comments
  - id (SERIAL PRIMARY KEY)
  - comment_hash (TEXT UNIQUE) - SHA256 hash for deduplication
  - comment_id (TEXT) - Instagram comment ID
  - processed_at (TIMESTAMP)
```

## 🚀 Next Steps

1. **Setup Instagram Access** (15-30 minutes)
   - Create Facebook Developer app
   - Generate access token
   - Update .env file

2. **Create Database Table** (1 minute)
   - Run SQL in Supabase
   - Verify table created

3. **Test Integration** (5 minutes)
   - Restart backend
   - Check status endpoint
   - Run sync endpoint
   - Verify leads in dashboard

4. **Schedule Regular Syncs** (optional)
   - Set up cron job or scheduler
   - Recommended: Every 4-6 hours
   - Example: `0 */4 * * * curl -X POST http://localhost:8000/api/instagram/sync`

## 📖 Documentation
Complete setup instructions are in `INSTAGRAM_SETUP.md`

## ⚠️ Important Notes

1. **Instagram Business Account Required**
   - Personal accounts won't work
   - Must be connected to Facebook Page

2. **Access Token Expiration**
   - Short-lived: 1 hour
   - Long-lived: 60 days
   - Page token: Never expires (recommended for production)

3. **Rate Limits**
   - API endpoint has rate limiting
   - Instagram Graph API has its own rate limits
   - Don't sync too frequently (4-6 hours recommended)

4. **Privacy & Compliance**
   - Follow Instagram API Terms of Service
   - Respect user privacy
   - Don't spam users based on comments

## ✅ Integration Status
- ✅ Code Complete
- ✅ Documentation Complete
- ⏳ Awaiting User Configuration (access token)
- ⏳ Awaiting Database Table Creation
- ⏳ Awaiting Testing
