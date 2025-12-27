-- Lead Generation Agent - Database Schema
-- Run this script in Supabase SQL Editor to set up all required tables

-- ============================================
-- 1. CREATE LEADS TABLE (if not exists)
-- ============================================
CREATE TABLE IF NOT EXISTS leads (
    id SERIAL PRIMARY KEY,
    source VARCHAR(50) NOT NULL,
    name VARCHAR(255),
    email VARCHAR(255),
    phone VARCHAR(50),
    company VARCHAR(255),
    message TEXT,
    score INTEGER DEFAULT 0,
    status VARCHAR(50) DEFAULT 'new',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    email_subject TEXT,
    llm_confidence INTEGER,
    intent_analysis JSONB
);

-- ============================================
-- 2. ADD NEW COLUMNS TO LEADS TABLE (if not exists)
-- ============================================
DO $$ 
BEGIN
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                  WHERE table_name='leads' AND column_name='email_subject') THEN
        ALTER TABLE leads ADD COLUMN email_subject TEXT;
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                  WHERE table_name='leads' AND column_name='llm_confidence') THEN
        ALTER TABLE leads ADD COLUMN llm_confidence INTEGER;
    END IF;
    
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                  WHERE table_name='leads' AND column_name='intent_analysis') THEN
        ALTER TABLE leads ADD COLUMN intent_analysis JSONB;
    END IF;
END $$;

-- ============================================
-- 3. CREATE LEAD_EVENTS TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS lead_events (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    event_type VARCHAR(100) NOT NULL,
    event_data JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    created_by VARCHAR(255)
);

-- ============================================
-- 4. CREATE GMAIL_TOKENS TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS gmail_tokens (
    user_id TEXT PRIMARY KEY,
    token TEXT NOT NULL,
    refresh_token TEXT,
    token_uri TEXT,
    client_id TEXT,
    client_secret TEXT,
    scopes TEXT[],
    expiry TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- ============================================
-- 5. CREATE PROCESSED_EMAILS TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS processed_emails (
    id SERIAL PRIMARY KEY,
    email_hash TEXT UNIQUE NOT NULL,
    processed_at TIMESTAMP DEFAULT NOW()
);

-- ============================================
-- 6. CREATE INDEXES FOR PERFORMANCE
-- ============================================
CREATE INDEX IF NOT EXISTS idx_leads_status ON leads(status);
CREATE INDEX IF NOT EXISTS idx_leads_score ON leads(score DESC);
CREATE INDEX IF NOT EXISTS idx_leads_created_at ON leads(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_lead_events_lead_id ON lead_events(lead_id);
CREATE INDEX IF NOT EXISTS idx_lead_events_type ON lead_events(event_type);
CREATE INDEX IF NOT EXISTS idx_processed_emails_hash ON processed_emails(email_hash);

-- ============================================
-- 7. VERIFY SETUP
-- ============================================
SELECT 'Setup completed successfully!' AS status;
SELECT table_name FROM information_schema.tables 
WHERE table_schema = 'public' 
AND table_name IN ('leads', 'lead_events', 'gmail_tokens', 'processed_emails');
