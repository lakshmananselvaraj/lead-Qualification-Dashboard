-- Lead Generation Agent - Database Schema Setup
-- Run this script in Supabase SQL Editor: https://fzilfbilvqkbaudkkvff.supabase.co

-- ============================================
-- 1. ADD MISSING COLUMNS TO EXISTING lead_scores TABLE
-- ============================================
DO $$ 
BEGIN
    -- Add email_subject column if it doesn't exist
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                  WHERE table_name='lead_scores' AND column_name='email_subject') THEN
        ALTER TABLE lead_scores ADD COLUMN email_subject TEXT;
        RAISE NOTICE 'Added email_subject column';
    END IF;
    
    -- Add llm_confidence column if it doesn't exist
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                  WHERE table_name='lead_scores' AND column_name='llm_confidence') THEN
        ALTER TABLE lead_scores ADD COLUMN llm_confidence INTEGER;
        RAISE NOTICE 'Added llm_confidence column';
    END IF;
    
    -- Add intent_analysis column if it doesn't exist
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                  WHERE table_name='lead_scores' AND column_name='intent_analysis') THEN
        ALTER TABLE lead_scores ADD COLUMN intent_analysis JSONB;
        RAISE NOTICE 'Added intent_analysis column';
    END IF;
END $$;

-- ============================================
-- 2. CREATE LEAD_EVENTS TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS lead_events (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER NOT NULL REFERENCES lead_scores(id) ON DELETE CASCADE,
    event_type VARCHAR(100) NOT NULL,
    event_data JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    created_by VARCHAR(255)
);

-- ============================================
-- 3. CREATE GMAIL_TOKENS TABLE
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
-- 4. CREATE PROCESSED_EMAILS TABLE
-- ============================================
CREATE TABLE IF NOT EXISTS processed_emails (
    id SERIAL PRIMARY KEY,
    email_hash TEXT UNIQUE NOT NULL,
    processed_at TIMESTAMP DEFAULT NOW()
);

-- ============================================
-- 5. CREATE INDEXES FOR PERFORMANCE
-- ============================================
CREATE INDEX IF NOT EXISTS idx_lead_scores_status ON lead_scores(status);
CREATE INDEX IF NOT EXISTS idx_lead_scores_score ON lead_scores(score DESC);
CREATE INDEX IF NOT EXISTS idx_lead_scores_created_at ON lead_scores(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_lead_events_lead_id ON lead_events(lead_id);
CREATE INDEX IF NOT EXISTS idx_lead_events_type ON lead_events(event_type);
CREATE INDEX IF NOT EXISTS idx_lead_events_created_at ON lead_events(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_processed_emails_hash ON processed_emails(email_hash);

-- ============================================
-- 6. VERIFY SETUP
-- ============================================
DO $$
BEGIN
    RAISE NOTICE '========================================';
    RAISE NOTICE 'Database setup completed successfully!';
    RAISE NOTICE '========================================';
END $$;

-- Show all tables
SELECT table_name, 
       (SELECT COUNT(*) FROM information_schema.columns WHERE columns.table_name = tables.table_name) as column_count
FROM information_schema.tables 
WHERE table_schema = 'public' 
AND table_name IN ('lead_scores', 'lead_events', 'gmail_tokens', 'processed_emails')
ORDER BY table_name;

-- Show lead_scores columns
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name = 'lead_scores'
ORDER BY ordinal_position;
