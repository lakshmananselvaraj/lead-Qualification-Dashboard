# Instagram Integration Setup Guide

## Overview
This guide will help you set up Instagram comment lead capture for your Lead Generation Agent.

## Prerequisites
- Instagram Business or Creator Account
- Facebook Page connected to your Instagram account
- Facebook Developer Account

## Step 1: Create Facebook Developer Account
1. Go to [Facebook Developers](https://developers.facebook.com/)
2. Click "Get Started" and log in with your Facebook account
3. Complete the registration process

## Step 2: Create a Facebook App
1. Go to [My Apps](https://developers.facebook.com/apps)
2. Click "Create App"
3. Select "Business" as the app type
4. Fill in app details:
   - **App Name**: Lead Generation Agent
   - **App Contact Email**: Your email
   - **Business Account**: Select or create one
5. Click "Create App"

## Step 3: Add Instagram Graph API Product
1. In your app dashboard, find "Instagram Graph API" in the product list
2. Click "Set Up" or "Add Product"
3. This adds Instagram capabilities to your app

## Step 4: Get Instagram Business Account ID
1. Go to [Facebook Business Suite](https://business.facebook.com/)
2. Click on "Settings" → "Instagram accounts"
3. Note your Instagram Business Account ID
4. Alternatively, you can use the API endpoint:
   ```
   GET https://graph.facebook.com/v21.0/me/accounts?access_token={YOUR_TOKEN}
   ```
   Then use the page ID to get Instagram account:
   ```
   GET https://graph.facebook.com/v21.0/{PAGE_ID}?fields=instagram_business_account&access_token={YOUR_TOKEN}
   ```

## Step 5: Generate Access Token

### Option A: Short-lived Token (for testing - 1 hour)
1. Go to [Graph API Explorer](https://developers.facebook.com/tools/explorer/)
2. Select your app from the dropdown
3. Click "Generate Access Token"
4. Grant permissions:
   - `instagram_basic`
   - `instagram_manage_comments`
   - `instagram_manage_insights`
   - `pages_read_engagement`
   - `pages_show_list`
5. Copy the generated access token

### Option B: Long-lived Token (60 days - recommended)
1. First get a short-lived token (Option A)
2. Exchange it for a long-lived token using this API call:
   ```bash
   curl -X GET "https://graph.facebook.com/v21.0/oauth/access_token?grant_type=fb_exchange_token&client_id={APP_ID}&client_secret={APP_SECRET}&fb_exchange_token={SHORT_LIVED_TOKEN}"
   ```
3. The response will contain a long-lived token valid for 60 days

### Option C: Never-expiring Token (for production)
1. Get a long-lived User Access Token (Option B)
2. Get Page Access Token:
   ```bash
   curl -X GET "https://graph.facebook.com/v21.0/me/accounts?access_token={LONG_LIVED_USER_TOKEN}"
   ```
3. This returns a Page Access Token that doesn't expire (as long as the app isn't revoked)

## Step 6: Configure Environment Variables
Add these to your `.env` file:

```env
# Instagram Configuration
INSTAGRAM_ENABLED=true
INSTAGRAM_ACCESS_TOKEN=your_long_lived_access_token_here
INSTAGRAM_USER_ID=your_instagram_business_account_id_here
```

## Step 7: Create Database Table
Run this SQL in your Supabase SQL Editor:

```sql
-- Create table for tracking processed Instagram comments
CREATE TABLE IF NOT EXISTS processed_instagram_comments (
    id SERIAL PRIMARY KEY,
    comment_hash TEXT UNIQUE NOT NULL,
    comment_id TEXT NOT NULL,
    processed_at TIMESTAMP DEFAULT NOW()
);

-- Create index for faster lookups
CREATE INDEX IF NOT EXISTS idx_processed_instagram_comments_hash 
    ON processed_instagram_comments(comment_hash);

-- Create index for comment ID lookups
CREATE INDEX IF NOT EXISTS idx_processed_instagram_comments_id 
    ON processed_instagram_comments(comment_id);
```

## Step 8: Test the Integration

### Check Configuration
```bash
curl http://localhost:8000/api/instagram/status
```

Expected response:
```json
{
  "instagram_enabled": true,
  "access_token_configured": true,
  "status": "ready"
}
```

### Sync Instagram Comments
```bash
curl -X POST http://localhost:8000/api/instagram/sync?hours_back=24
```

Expected response:
```json
{
  "success": true,
  "leads_processed": 5,
  "leads_created": 3,
  "message": "Instagram comments processed successfully"
}
```

## Step 9: Verify Leads in Dashboard
1. Open your dashboard at `http://localhost:3000`
2. Look for leads with source = "instagram"
3. Check that lead scores and statuses are correctly assigned

## How It Works

### Lead Detection
The system looks for Instagram comments with lead intent keywords:
- **Interest**: interested, interest, tell me more
- **Pricing**: price, cost, how much, pricing
- **Contact**: quote, contact, email, dm, reach out
- **Demo**: demo, trial, try
- **Needs**: need, want, looking for

### Spam Filtering
Automatically filters out spam comments containing:
- follow back, f4f, follow4follow
- check my profile, check out my page
- buy followers, gain followers
- Excessive emojis (>3 in a row)

### Lead Enrichment
For each qualifying comment, the system:
1. Extracts contact information (emails, phone numbers)
2. Analyzes intent using Gemini LLM
3. Calculates lead score (0-100)
4. Classifies as hot/warm/cold
5. Creates automated events (email, call, meeting)

## Best Practices

### Token Security
- Never commit tokens to version control
- Use environment variables only
- Rotate tokens periodically
- Use long-lived or page tokens for production

### Sync Frequency
- Run manual syncs: Every 4-6 hours
- Or set up a cron job:
  ```bash
  # Every 4 hours
  0 */4 * * * curl -X POST http://localhost:8000/api/instagram/sync?hours_back=6
  ```

### Comment Management
- Respond to lead comments promptly
- Monitor dashboard for new Instagram leads
- Set up notifications for hot leads

### Privacy & Compliance
- Ensure you have proper permissions to process comments
- Follow Instagram's API Terms of Service
- Respect user privacy and data protection laws
- Don't spam users based on their comments

## Troubleshooting

### "Invalid Access Token" Error
- Token may have expired (short-lived tokens expire in 1 hour)
- Generate a new long-lived token
- Verify token in Graph API Explorer

### "Instagram Business Account Not Found"
- Ensure your Instagram account is a Business or Creator account
- Verify the account is connected to a Facebook Page
- Check INSTAGRAM_USER_ID in .env matches your actual ID

### "No Comments Found"
- Verify your posts have comments
- Check hours_back parameter (default: 24)
- Ensure comments aren't older than requested timeframe

### "Permission Denied" Error
- Re-authorize app with required permissions
- Check App Review status in Facebook Developer Console
- Verify Instagram account permissions

## API Endpoints

### GET /api/instagram/status
Check Instagram integration status

### POST /api/instagram/sync
Process Instagram comments and create leads

**Query Parameters:**
- `hours_back` (optional, default: 24): How many hours back to fetch comments

**Response:**
```json
{
  "success": true,
  "leads_processed": 10,
  "leads_created": 5,
  "message": "Instagram comments processed successfully"
}
```

## Additional Resources
- [Instagram Graph API Documentation](https://developers.facebook.com/docs/instagram-api)
- [Instagram Business Account Setup](https://help.instagram.com/502981923235522)
- [Facebook Page Connection](https://www.facebook.com/business/help/898752960195806)
- [Access Token Debugger](https://developers.facebook.com/tools/debug/accesstoken/)

## Support
If you encounter issues:
1. Check the application logs for detailed error messages
2. Verify all environment variables are set correctly
3. Test your access token in Graph API Explorer
4. Ensure your Instagram account meets all requirements
