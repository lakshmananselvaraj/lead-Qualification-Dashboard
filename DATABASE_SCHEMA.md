# Database Schema Extensions

This document describes the database schema changes required for the new features.

## New Tables

### gmail_tokens
Stores Gmail OAuth2 tokens for email integration.

```sql
CREATE TABLE gmail_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    access_token TEXT NOT NULL,
    refresh_token TEXT,
    token_expiry TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### processed_emails
Tracks processed emails to prevent duplicate ingestion.

```sql
CREATE TABLE processed_emails (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email_id TEXT NOT NULL UNIQUE,
    message_id TEXT NOT NULL,
    email_hash TEXT NOT NULL,
    processed_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_processed_emails_email_id ON processed_emails(email_id);
CREATE INDEX idx_processed_emails_hash ON processed_emails(email_hash);
```

## Table Extensions

### leads
Add new columns to existing leads table (non-breaking changes):

```sql
ALTER TABLE leads 
ADD COLUMN IF NOT EXISTS email_subject TEXT,
ADD COLUMN IF NOT EXISTS llm_confidence INTEGER,
ADD COLUMN IF NOT EXISTS intent_analysis JSONB;

CREATE INDEX IF NOT EXISTS idx_leads_email_subject ON leads(email_subject);
CREATE INDEX IF NOT EXISTS idx_leads_llm_confidence ON leads(llm_confidence);
```

**Note:** All new columns are nullable, so existing data is not affected.

## Intent Analysis JSONB Structure

The `intent_analysis` column stores a JSON object with the following structure:

```json
{
  "buying_intent": 85,
  "urgency": "high",
  "project_scale": "large",
  "decision_maker": true,
  "confidence_score": 90,
  "key_signals": ["pricing", "demo", "implementation"],
  "recommended_action": "immediate_contact"
}
```

## Existing Tables (No Changes)

- `leads` - Core lead data (extended with new fields)
- `lead_events` - Event tracking (no changes required)
