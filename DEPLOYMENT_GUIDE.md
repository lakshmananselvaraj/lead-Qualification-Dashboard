# 🚀 Complete Deployment Guide

> **Step-by-step guide to deploy the AI Lead Qualification Agent on a new machine**

This guide will help you set up the entire project from scratch, including all dependencies, database setup, and configuration.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [System Requirements](#system-requirements)
3. [Installation Steps](#installation-steps)
4. [Database Setup](#database-setup)
5. [Environment Configuration](#environment-configuration)
6. [Running the Application](#running-the-application)
7. [Verification & Testing](#verification--testing)
8. [Optional Features Setup](#optional-features-setup)
9. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Accounts
- ✅ **Supabase Account** - [Sign up](https://supabase.com)
- ✅ **Google Cloud Account** (for Gemini API) - [Sign up](https://console.cloud.google.com)
- ⚠️ **Gmail Account** (optional - for email integration)
- ⚠️ **Facebook Developer Account** (optional - for Instagram integration)

### Required Software
- Python 3.11 or higher
- Node.js 18.x or higher
- Git (optional, for cloning)
- Text editor (VS Code recommended)

---

## System Requirements

### Minimum Requirements
- **OS**: Windows 10/11, macOS 10.15+, or Linux
- **RAM**: 4 GB
- **Storage**: 2 GB free space
- **Internet**: Stable connection required

### Recommended Requirements
- **OS**: Windows 11 or macOS 12+
- **RAM**: 8 GB or more
- **Storage**: 5 GB free space
- **CPU**: 4+ cores

---

## Installation Steps

### Step 1: Install Python 3.11

#### Windows
```bash
# Download Python 3.11 from python.org
# https://www.python.org/downloads/

# Verify installation
python --version
# or
py -3.11 --version

# Should output: Python 3.11.x
```

#### macOS
```bash
# Using Homebrew
brew install python@3.11

# Verify installation
python3.11 --version
```

#### Linux (Ubuntu/Debian)
```bash
# Add deadsnakes PPA
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt update

# Install Python 3.11
sudo apt install python3.11 python3.11-venv python3.11-dev

# Verify installation
python3.11 --version
```

### Step 2: Install Node.js 18+

#### Windows
```bash
# Download from nodejs.org
# https://nodejs.org/

# Verify installation
node --version
npm --version

# Should output: v18.x.x or higher
```

#### macOS
```bash
# Using Homebrew
brew install node@18

# Verify installation
node --version
npm --version
```

#### Linux (Ubuntu/Debian)
```bash
# Using NodeSource repository
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Verify installation
node --version
npm --version
```

### Step 3: Download/Clone Project

#### Option A: Download ZIP
1. Download the project ZIP file
2. Extract to desired location (e.g., `D:\Projects\Lead Generation Agent`)
3. Open terminal/command prompt in that directory

#### Option B: Clone from Git
```bash
# If project is on GitHub/GitLab
git clone <repository-url>
cd "Lead Generation Agent"
```

### Step 4: Install Python Dependencies

```bash
# Navigate to project root
cd "D:\Jaii's\Lead Generation Agent"

# Create virtual environment (recommended)
py -3.11 -m venv venv

# Activate virtual environment
# Windows PowerShell:
.\venv\Scripts\Activate.ps1

# Windows CMD:
.\venv\Scripts\activate.bat

# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Verify installation
pip list
```

**Expected packages:**
```
fastapi==0.104.1
uvicorn==0.24.0
supabase==2.7.0
pydantic==2.5.0
pydantic-settings==2.1.0
google-generativeai==0.3.0
httpx==0.25.2
python-multipart==0.0.6
python-jose[cryptography]==3.3.0
google-auth==2.25.0
google-auth-oauthlib==1.1.0
google-auth-httplib2==0.1.1
google-api-python-client==2.108.0
requests==2.31.0
```

### Step 5: Install Frontend Dependencies

```bash
# Navigate to frontend directory
cd frontend

# Install Node.js packages
npm install

# Verify installation
npm list --depth=0

# Go back to project root
cd ..
```

**Expected packages:**
```
react@18.2.0
react-dom@18.2.0
react-router-dom@6.20.0
axios@1.6.2
tailwindcss@3.3.6
vite@5.0.7
```

---

## Database Setup

### Step 1: Create Supabase Project

1. Go to [Supabase Dashboard](https://app.supabase.com)
2. Click "New Project"
3. Fill in details:
   - **Name**: Lead Generation Agent
   - **Database Password**: [Choose strong password]
   - **Region**: [Choose closest region]
4. Click "Create new project"
5. Wait for project to initialize (2-3 minutes)

### Step 2: Get Supabase Credentials

1. In your project dashboard, go to **Settings** → **API**
2. Copy these values (you'll need them later):
   - **Project URL**: `https://xxxxx.supabase.co`
   - **anon public key**: `eyJhbGciOiJIUzI1Ni...`
   - **service_role key**: `eyJhbGciOiJIUzI1Ni...` (click "Reveal")

### Step 3: Create Database Tables

1. In Supabase dashboard, go to **SQL Editor**
2. Click "New Query"
3. Copy and paste the following SQL:

```sql
-- ============================================================================
-- LEAD GENERATION AGENT - DATABASE SCHEMA
-- ============================================================================

-- ============================================================================
-- 1. LEAD SCORES TABLE (Main lead storage)
-- ============================================================================
CREATE TABLE IF NOT EXISTS lead_scores (
    id SERIAL PRIMARY KEY,
    name TEXT,
    email TEXT,
    phone TEXT,
    company TEXT,
    role TEXT,
    company_type TEXT,
    project_size TEXT,
    active_projects INTEGER,
    timeline TEXT,
    source TEXT NOT NULL,
    email_subject TEXT,
    raw_message TEXT,
    score INTEGER DEFAULT 0,
    status TEXT DEFAULT 'cold',
    llm_confidence INTEGER,
    intent_analysis JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Indexes for lead_scores
CREATE INDEX IF NOT EXISTS idx_lead_scores_email ON lead_scores(email);
CREATE INDEX IF NOT EXISTS idx_lead_scores_status ON lead_scores(status);
CREATE INDEX IF NOT EXISTS idx_lead_scores_source ON lead_scores(source);
CREATE INDEX IF NOT EXISTS idx_lead_scores_created_at ON lead_scores(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_lead_scores_score ON lead_scores(score DESC);

-- ============================================================================
-- 2. LEAD EVENTS TABLE (Track follow-up actions)
-- ============================================================================
CREATE TABLE IF NOT EXISTS lead_events (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER REFERENCES lead_scores(id) ON DELETE CASCADE,
    event_type TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT NOW(),
    created_by TEXT
);

-- Indexes for lead_events
CREATE INDEX IF NOT EXISTS idx_lead_events_lead_id ON lead_events(lead_id);
CREATE INDEX IF NOT EXISTS idx_lead_events_type ON lead_events(event_type);
CREATE INDEX IF NOT EXISTS idx_lead_events_created_at ON lead_events(created_at DESC);

-- ============================================================================
-- 3. GMAIL TOKENS TABLE (OAuth tokens for Gmail integration)
-- ============================================================================
CREATE TABLE IF NOT EXISTS gmail_tokens (
    id SERIAL PRIMARY KEY,
    user_id TEXT UNIQUE NOT NULL,
    access_token TEXT NOT NULL,
    refresh_token TEXT NOT NULL,
    token_expiry TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Indexes for gmail_tokens
CREATE INDEX IF NOT EXISTS idx_gmail_tokens_user_id ON gmail_tokens(user_id);
CREATE INDEX IF NOT EXISTS idx_gmail_tokens_expiry ON gmail_tokens(token_expiry);

-- ============================================================================
-- 4. PROCESSED EMAILS TABLE (Prevent duplicate email processing)
-- ============================================================================
CREATE TABLE IF NOT EXISTS processed_emails (
    id SERIAL PRIMARY KEY,
    message_id TEXT UNIQUE NOT NULL,
    processed_at TIMESTAMP DEFAULT NOW()
);

-- Indexes for processed_emails
CREATE INDEX IF NOT EXISTS idx_processed_emails_message_id ON processed_emails(message_id);
CREATE INDEX IF NOT EXISTS idx_processed_emails_processed_at ON processed_emails(processed_at DESC);

-- ============================================================================
-- 5. PROCESSED INSTAGRAM COMMENTS TABLE (Prevent duplicate comment processing)
-- ============================================================================
CREATE TABLE IF NOT EXISTS processed_instagram_comments (
    id SERIAL PRIMARY KEY,
    comment_hash TEXT UNIQUE NOT NULL,
    comment_id TEXT NOT NULL,
    processed_at TIMESTAMP DEFAULT NOW()
);

-- Indexes for processed_instagram_comments
CREATE INDEX IF NOT EXISTS idx_processed_instagram_comments_hash ON processed_instagram_comments(comment_hash);
CREATE INDEX IF NOT EXISTS idx_processed_instagram_comments_id ON processed_instagram_comments(comment_id);
CREATE INDEX IF NOT EXISTS idx_processed_instagram_comments_processed_at ON processed_instagram_comments(processed_at DESC);

-- ============================================================================
-- VERIFY TABLES CREATED
-- ============================================================================
SELECT 
    table_name,
    (SELECT COUNT(*) FROM information_schema.columns WHERE table_name = t.table_name) as column_count
FROM information_schema.tables t
WHERE table_schema = 'public'
AND table_name IN (
    'lead_scores',
    'lead_events',
    'gmail_tokens',
    'processed_emails',
    'processed_instagram_comments'
)
ORDER BY table_name;

-- Expected output: 5 tables listed
```

4. Click "Run" or press `Ctrl+Enter`
5. You should see: "Success. No rows returned"
6. Verify tables created by running:

```sql
-- Check all tables exist
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'public';
```

You should see:
- `lead_scores`
- `lead_events`
- `gmail_tokens`
- `processed_emails`
- `processed_instagram_comments`

---

## Environment Configuration

### Step 1: Get Google Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Click "Get API Key"
3. Click "Create API key in new project"
4. Copy the API key (starts with `AIza...`)
5. Save it securely

### Step 2: Generate JWT Secret Key

```bash
# Option 1: Using Python
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Option 2: Using OpenSSL (macOS/Linux)
openssl rand -base64 32

# Option 3: Use any random string generator
# Example: lead-gen-2025-secure-key-your-project-name
```

### Step 3: Create .env File

1. In project root directory, create a file named `.env`
2. Copy the following template and fill in your values:

```env
# ============================================================================
# SUPABASE CONFIGURATION
# ============================================================================
# Get these from: Supabase Dashboard → Settings → API
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your_anon_public_key_here
SUPABASE_SERVICE_KEY=your_service_role_key_here

# ============================================================================
# LLM CONFIGURATION (Google Gemini)
# ============================================================================
# Provider: "gemini" or "openai" (we use gemini)
LLM_PROVIDER=gemini

# Get Gemini API key from: https://makersuite.google.com/app/apikey
GEMINI_API_KEY=AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
GEMINI_MODEL=gemini-2.5-flash

# LLM Settings
LLM_TEMPERATURE=0.3
LLM_MAX_TOKENS=1000
LLM_ENABLED=true

# ============================================================================
# OPENAI CONFIGURATION (Optional - not used if using Gemini)
# ============================================================================
OPENAI_API_KEY=your_openai_key_here
OPENAI_MODEL=gpt-4-turbo-preview

# ============================================================================
# GMAIL INTEGRATION (Optional - Set to false if not using)
# ============================================================================
GMAIL_ENABLED=false
GMAIL_CLIENT_ID=YOUR_GOOGLE_CLIENT_ID.apps.googleusercontent.com
GMAIL_CLIENT_SECRET=GOCSPX-YOUR_CLIENT_SECRET
GMAIL_MARK_AS_READ=true

# ============================================================================
# INSTAGRAM INTEGRATION (Optional - Set to false if not using)
# ============================================================================
INSTAGRAM_ENABLED=false
INSTAGRAM_ACCESS_TOKEN=YOUR_INSTAGRAM_ACCESS_TOKEN
INSTAGRAM_USER_ID=YOUR_INSTAGRAM_BUSINESS_ACCOUNT_ID

# ============================================================================
# SECURITY CONFIGURATION
# ============================================================================
# Generate with: python -c "import secrets; print(secrets.token_urlsafe(32))"
JWT_SECRET_KEY=your_generated_secret_key_here
JWT_ALGORITHM=HS256

# ============================================================================
# APPLICATION SETTINGS
# ============================================================================
ENVIRONMENT=development
LOG_LEVEL=INFO
API_V1_PREFIX=/api

# ============================================================================
# RATE LIMITING
# ============================================================================
RATE_LIMIT_ENABLED=true
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_PER_HOUR=1000
```

### Step 4: Update .env with Your Values

**Example of filled .env:**
```env
# Supabase (from Step 2 above)
SUPABASE_URL=https://abcdefghijk.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImFiY2RlZmdoaWprIiwicm9sZSI6ImFub24iLCJpYXQiOjE3MDAwMDAwMDAsImV4cCI6MjAxNTU3NjAwMH0.xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
SUPABASE_SERVICE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImFiY2RlZmdoaWprIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTcwMDAwMDAwMCwiZXhwIjoyMDE1NTc2MDAwfQ.yyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyy

# Gemini API (from Step 1 above)
LLM_PROVIDER=gemini
GEMINI_API_KEY=AIzaSyD1234567890abcdefghijklmnopqrstuvw
GEMINI_MODEL=gemini-2.5-flash
LLM_ENABLED=true
LLM_TEMPERATURE=0.3
LLM_MAX_TOKENS=1000

# Security (generated in Step 2)
JWT_SECRET_KEY=xK9mP2nQ8vR5wT3yU7bC4dE6fG1hJ0kL
JWT_ALGORITHM=HS256

# Basic Settings
ENVIRONMENT=development
LOG_LEVEL=INFO
API_V1_PREFIX=/api

# Features (Gmail and Instagram disabled for now)
GMAIL_ENABLED=false
INSTAGRAM_ENABLED=false

# Rate Limiting
RATE_LIMIT_ENABLED=true
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_PER_HOUR=1000
```

### Step 5: Verify .env File

```bash
# Check .env file exists
# Windows:
dir .env

# macOS/Linux:
ls -la .env

# View content (be careful - contains secrets!)
# Windows:
type .env

# macOS/Linux:
cat .env
```

⚠️ **IMPORTANT**: Never commit `.env` to version control (Git). Add to `.gitignore`:
```bash
echo ".env" >> .gitignore
```

---

## Running the Application

### Step 1: Start Backend Server

Open **Terminal 1** (PowerShell/Terminal):

```bash
# Navigate to project root
cd "D:\Jaii's\Lead Generation Agent"

# Activate virtual environment (if created)
# Windows:
.\venv\Scripts\Activate.ps1
# macOS/Linux:
source venv/bin/activate

# Start FastAPI server
py -3.11 -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# Alternative (if py -3.11 doesn't work):
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Expected Output:**
```
INFO:     Will watch for changes in these directories: ['D:\\Jaii's\\Lead Generation Agent']
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using WatchFiles
INFO:     Starting Lead Qualification Agent...
INFO:     Environment: development
INFO:     LLM Enabled: True
INFO:     Gmail Enabled: False
INFO:     Instagram Enabled: False
INFO:     Rate Limiting Enabled: True
INFO:     Database initialized
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

✅ Backend is now running on: http://127.0.0.1:8000

### Step 2: Start Frontend Development Server

Open **Terminal 2** (new terminal window):

```bash
# Navigate to frontend directory
cd "D:\Jaii's\Lead Generation Agent\frontend"

# Start Vite development server
npm run dev
```

**Expected Output:**
```
  VITE v5.0.7  ready in 1234 ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: use --host to expose
  ➜  press h + enter to show help
```

✅ Frontend is now running on: http://localhost:3000

### Step 3: Keep Both Terminals Running

- **Terminal 1**: Backend (FastAPI) - DO NOT CLOSE
- **Terminal 2**: Frontend (React) - DO NOT CLOSE

---

## Verification & Testing

### Step 1: Check Backend API

Open browser and visit:
- **API Root**: http://127.0.0.1:8000/
- **API Docs**: http://127.0.0.1:8000/docs (Interactive Swagger UI)
- **Health Check**: http://127.0.0.1:8000/api/dashboard/summary

**Expected Response** (http://127.0.0.1:8000/):
```json
{
  "message": "Lead Qualification Agent API",
  "status": "running",
  "environment": "development",
  "features": {
    "llm_enabled": true,
    "gmail_enabled": false,
    "instagram_enabled": false
  }
}
```

### Step 2: Check Frontend Dashboard

Open browser and visit:
- **Dashboard**: http://localhost:3000/

You should see:
- Navigation bar with "Dashboard" and "Capture Lead"
- Summary cards (Total Leads: 0, Hot Leads: 0, etc.)
- Empty leads table with message "No leads found"

### Step 3: Test Lead Submission

1. Click **"Capture Lead"** in navigation
2. Fill in the form:
   - Name: John Doe
   - Email: john@example.com
   - Company: Test Company
   - Role: Project Manager
   - Company Type: Contractor
   - Project Size: Medium
   - Active Projects: 3
   - Timeline: This Quarter
   - Message: "I'm interested in learning more about your platform"
3. Click **"Submit Lead"**
4. You should see success message
5. Navigate back to **Dashboard**
6. You should see your lead in the table with a score and status

### Step 4: Check Database

Go to Supabase Dashboard → Table Editor → `lead_scores`

You should see your test lead:
- Name: John Doe
- Email: john@example.com
- Score: ~60-80 (calculated by AI)
- Status: warm or hot
- Source: form

### Step 5: Test API Endpoints

Using browser or curl:

```bash
# Get dashboard summary
curl http://127.0.0.1:8000/api/dashboard/summary

# Get all leads
curl http://127.0.0.1:8000/api/dashboard/leads

# Search leads
curl http://127.0.0.1:8000/api/dashboard/leads/search?query=john
```

---

## Optional Features Setup

### Gmail Integration

If you want to enable Gmail lead capture:

1. Follow **[GMAIL_SETUP.md](GMAIL_SETUP.md)** (30-45 minutes)
2. Update `.env`:
   ```env
   GMAIL_ENABLED=true
   GMAIL_CLIENT_ID=your_client_id
   GMAIL_CLIENT_SECRET=your_client_secret
   ```
3. Restart backend server
4. Authorize Gmail: http://localhost:8000/api/gmail/oauth/authorize
5. Test sync: `curl -X POST http://localhost:8000/api/gmail/sync`

### Instagram Integration

If you want to enable Instagram comment capture:

1. Follow **[INSTAGRAM_SETUP.md](INSTAGRAM_SETUP.md)** (15-30 minutes)
2. Update `.env`:
   ```env
   INSTAGRAM_ENABLED=true
   INSTAGRAM_ACCESS_TOKEN=your_token
   INSTAGRAM_USER_ID=your_ig_business_id
   ```
3. Restart backend server
4. Test sync: `curl -X POST http://localhost:8000/api/instagram/sync`

### Quick Reference: [QUICK_START_GUIDE.md](QUICK_START_GUIDE.md)

---

## Troubleshooting

### Issue 1: Python Command Not Found

```bash
# Error: 'python' is not recognized

# Solution: Try these alternatives
py --version
py -3.11 --version
python3 --version
python3.11 --version

# Use whichever works in your commands
```

### Issue 2: Port Already in Use

```bash
# Error: Address already in use: 127.0.0.1:8000

# Solution 1: Kill process using port 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID_NUMBER> /F

# macOS/Linux:
lsof -ti:8000 | xargs kill -9

# Solution 2: Use different port
py -3.11 -m uvicorn app.main:app --reload --port 8001
```

### Issue 3: Module Not Found Error

```bash
# Error: ModuleNotFoundError: No module named 'fastapi'

# Solution: Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Or install specific package
pip install fastapi uvicorn
```

### Issue 4: Supabase Connection Error

```bash
# Error: Failed to connect to Supabase

# Check:
1. SUPABASE_URL in .env is correct
2. SUPABASE_KEY in .env is correct (anon key, not service key for this check)
3. Supabase project is not paused
4. Internet connection is working

# Test connection:
py -3.11 -c "from supabase import create_client; print('OK')"
```

### Issue 5: Frontend Won't Start

```bash
# Error: npm ERR! missing script: dev

# Solution 1: Reinstall node_modules
cd frontend
rm -rf node_modules package-lock.json
npm install

# Solution 2: Check package.json has "dev" script
# Should contain: "dev": "vite"
```

### Issue 6: Gemini API Error

```bash
# Error: API key not valid

# Check:
1. GEMINI_API_KEY in .env is correct
2. API key starts with "AIza"
3. No extra spaces or quotes around key

# Test API key:
curl -H "Content-Type: application/json" \
  -d '{"contents":[{"parts":[{"text":"test"}]}]}' \
  "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key=YOUR_API_KEY"
```

### Issue 7: Database Table Doesn't Exist

```bash
# Error: relation "lead_scores" does not exist

# Solution: Re-run database schema
# Go to Supabase SQL Editor and run the schema from "Database Setup" section above
```

### Issue 8: CORS Error in Browser

```bash
# Error: CORS policy: No 'Access-Control-Allow-Origin' header

# Solution: Ensure backend is running on 127.0.0.1, not localhost
# In vite.config.js, proxy target should be: http://127.0.0.1:8000
```

### Issue 9: .env File Not Loading

```bash
# Error: Environment variables not found

# Check:
1. File is named exactly ".env" (not .env.txt)
2. File is in project root directory
3. No BOM characters (save as UTF-8 without BOM)
4. Restart backend server after changes

# Windows: Show file extensions
# File Explorer → View → Show file extensions
```

### Issue 10: Virtual Environment Issues

```bash
# Error: Cannot activate virtual environment

# Solution: Create new virtual environment
# Windows:
py -3.11 -m venv venv
.\venv\Scripts\Activate.ps1

# If PowerShell execution policy error:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# macOS/Linux:
python3.11 -m venv venv
source venv/bin/activate
```

---

## Production Deployment

### Environment Changes

For production, update `.env`:
```env
ENVIRONMENT=production
LOG_LEVEL=WARNING
RATE_LIMIT_ENABLED=true
```

### Security Checklist

- [ ] Change JWT_SECRET_KEY to strong random value
- [ ] Use HTTPS for all connections
- [ ] Enable Supabase Row Level Security (RLS)
- [ ] Restrict CORS origins (not "*")
- [ ] Set up proper authentication
- [ ] Enable rate limiting
- [ ] Set up monitoring and logging
- [ ] Regular backups of database
- [ ] Use environment-specific secrets
- [ ] Never commit .env to version control

### Hosting Options

**Backend (FastAPI):**
- Heroku
- Railway
- Render
- AWS EC2
- Google Cloud Run
- DigitalOcean App Platform

**Frontend (React):**
- Vercel (recommended)
- Netlify
- GitHub Pages
- AWS S3 + CloudFront
- Firebase Hosting

---

## Summary

### What You've Set Up

✅ **Backend**: FastAPI server with AI lead qualification
✅ **Frontend**: React dashboard for lead management
✅ **Database**: Supabase PostgreSQL with 5 tables
✅ **LLM**: Google Gemini for intelligent analysis
✅ **Features**: Form submission, scoring, classification

### Verification Checklist

- [ ] Python 3.11 installed
- [ ] Node.js 18+ installed
- [ ] All Python packages installed (`pip list`)
- [ ] All Node packages installed (`npm list`)
- [ ] Supabase project created
- [ ] All database tables created (5 tables)
- [ ] `.env` file created with all values
- [ ] Gemini API key working
- [ ] Backend starts without errors
- [ ] Frontend starts without errors
- [ ] Can access http://127.0.0.1:8000/docs
- [ ] Can access http://localhost:3000
- [ ] Can submit test lead successfully
- [ ] Lead appears in database
- [ ] Lead appears in dashboard

### Next Steps

1. ✅ Test form submissions
2. ✅ Review dashboard functionality
3. ⚠️ (Optional) Set up Gmail integration - [GMAIL_SETUP.md](GMAIL_SETUP.md)
4. ⚠️ (Optional) Set up Instagram integration - [INSTAGRAM_SETUP.md](INSTAGRAM_SETUP.md)
5. 📚 Read [README.md](README.md) for complete documentation
6. 🚀 Start capturing leads!

---

## Support Files

- **[README.md](README.md)** - Complete project documentation
- **[QUICK_START_GUIDE.md](QUICK_START_GUIDE.md)** - Gmail + Instagram setup
- **[GMAIL_SETUP.md](GMAIL_SETUP.md)** - Gmail OAuth2 setup (detailed)
- **[INSTAGRAM_SETUP.md](INSTAGRAM_SETUP.md)** - Instagram Graph API setup
- **[INSTAGRAM_INTEGRATION.md](INSTAGRAM_INTEGRATION.md)** - Technical implementation

---

## Contact

For issues or questions:
1. Check this guide thoroughly
2. Review error messages in terminal
3. Check application logs
4. Verify all environment variables
5. Test with simple curl commands

---

**🎉 Congratulations! Your AI Lead Qualification Agent is ready to use!**
