# Quick Start Guide

## 1. Create .env file

Copy the example and configure:

```bash
Copy-Item .env.example .env
```

Then edit `.env` with your credentials:

### Required Configuration:

```env
# Supabase (Required)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_anon_key
SUPABASE_SERVICE_KEY=your_service_role_key

# LLM Provider (Required - Choose one)
LLM_PROVIDER=gemini

# Gemini API (if using Gemini)
GEMINI_API_KEY=your_gemini_api_key_from_ai_studio
GEMINI_MODEL=gemini-1.5-flash

# Optional: OpenAI (if you switch to OpenAI)
# OPENAI_API_KEY=your_openai_api_key
# OPENAI_MODEL=gpt-4-turbo-preview

# Feature Flags
LLM_ENABLED=true
GMAIL_ENABLED=false
RATE_LIMIT_ENABLED=true

# Security
JWT_SECRET_KEY=generate_a_secure_random_string_here
```

## 2. Get API Keys

### Gemini API Key (Free):
1. Go to https://aistudio.google.com/app/apikey
2. Click "Create API Key"
3. Copy the key to your `.env` file

### Supabase:
1. Go to https://supabase.com
2. Create a project
3. Go to Settings → API
4. Copy URL and keys to `.env`

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## 4. Setup Database

Run this SQL in your Supabase SQL Editor:

```sql
-- Leads table
CREATE TABLE leads (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name TEXT,
    email TEXT,
    company TEXT,
    role TEXT,
    company_type TEXT,
    project_size TEXT,
    active_projects INTEGER,
    timeline TEXT,
    source TEXT NOT NULL DEFAULT 'form',
    email_subject TEXT,
    raw_message TEXT,
    score INTEGER DEFAULT 0,
    status TEXT DEFAULT 'cold',
    llm_confidence INTEGER,
    intent_analysis JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Lead events table
CREATE TABLE lead_events (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    lead_id UUID REFERENCES leads(id) ON DELETE CASCADE,
    event_type TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Gmail tokens (if using Gmail integration)
CREATE TABLE gmail_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    access_token TEXT NOT NULL,
    refresh_token TEXT,
    token_expiry TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Processed emails (if using Gmail integration)
CREATE TABLE processed_emails (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email_id TEXT NOT NULL UNIQUE,
    message_id TEXT NOT NULL,
    email_hash TEXT NOT NULL,
    processed_at TIMESTAMP DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_leads_email ON leads(email);
CREATE INDEX idx_leads_status ON leads(status);
CREATE INDEX idx_leads_source ON leads(source);
CREATE INDEX idx_leads_score ON leads(score);
CREATE INDEX idx_lead_events_lead_id ON lead_events(lead_id);
CREATE INDEX idx_processed_emails_email_id ON processed_emails(email_id);
```

## 5. Run Backend

```bash
uvicorn app.main:app --reload
```

Backend will run on: http://localhost:8000

## 6. Run Frontend (in another terminal)

```bash
cd frontend
npm install
npm run dev
```

Frontend will run on: http://localhost:5173

## 7. Test the API

Visit: http://localhost:8000/docs

You should see:
- Feature flags in the root endpoint
- LLM Provider: gemini
- All API endpoints

## Common Issues

### "LLM_PROVIDER not configured"
- Make sure `.env` has `LLM_PROVIDER=gemini`

### "GEMINI_API_KEY not found"
- Get free key from https://aistudio.google.com/app/apikey
- Add to `.env` file

### "Supabase connection failed"
- Check SUPABASE_URL and keys in `.env`
- Make sure tables are created

### "Module not found"
- Run `pip install -r requirements.txt` again

## Next Steps

1. ✅ Create leads via form: http://localhost:5173
2. ✅ View dashboard: http://localhost:5173
3. ✅ Check API docs: http://localhost:8000/docs
4. 📧 Enable Gmail (optional): Set `GMAIL_ENABLED=true` and configure OAuth
