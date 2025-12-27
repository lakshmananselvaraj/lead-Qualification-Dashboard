# 🚀 AI Lead Qualification Agent

> **Intelligent, automated lead capture and qualification system for Construction Management SaaS**

An AI-powered platform that automatically captures, qualifies, and scores leads from multiple sources (web forms, Gmail, Instagram) using Google Gemini for intelligent analysis. Built with FastAPI, React, and Supabase.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104.1-green)
![React](https://img.shields.io/badge/React-18.x-cyan)
![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL-orange)
![Google Gemini](https://img.shields.io/badge/LLM-Google%20Gemini-red)

---

## 📋 Table of Contents

- [Features](#-features)
- [How It Works](#-how-it-works)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Complete Flow](#-complete-flow)
- [Quick Start](#-quick-start)
- [Detailed Setup](#-detailed-setup)
- [API Documentation](#-api-documentation)
- [Project Structure](#-project-structure)
- [Configuration](#-configuration)
- [Usage Examples](#-usage-examples)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)

---

## ✨ Features

### 🎯 Multi-Source Lead Capture
- ✅ **Web Form Submission** - Direct lead capture from your website
- ✅ **Gmail Integration** - Automatic lead extraction from emails via OAuth2
- ✅ **Instagram Comments** - Capture leads from Instagram post comments
- ✅ **Deduplication** - Prevents duplicate lead processing across all sources

### 🤖 AI-Powered Qualification
- ✅ **Google Gemini Integration** - Advanced LLM analysis for lead intent
- ✅ **Intelligent Scoring** - Automatic lead scoring (0-100) based on multiple factors
- ✅ **Status Classification** - Hot (80-100), Warm (60-79), Cold (0-59)
- ✅ **Intent Analysis** - Detects demo requests, pricing inquiries, partnerships
- ✅ **Urgency Detection** - Identifies high/medium/low urgency leads
- ✅ **Buying Signals** - Extracts keywords indicating purchase intent

### 📊 Smart Lead Management
- ✅ **Real-time Dashboard** - Beautiful React UI with live lead updates
- ✅ **Lead Search & Filter** - Search by name, email, company, status
- ✅ **Detailed Lead Profiles** - Full contact info, scores, analysis, history
- ✅ **Summary Cards** - Total leads, hot/warm/cold counts, conversion rates
- ✅ **Lead Events** - Automated follow-up task creation

### 🔄 Automated Workflows
- ✅ **Auto Event Creation** - Email, call, and meeting tasks based on lead score
- ✅ **Email Parsing** - Extracts contact info from email signatures
- ✅ **Contact Extraction** - Finds emails and phone numbers in text
- ✅ **Spam Filtering** - Removes spam comments and marketing emails
- ✅ **Token Management** - Automatic OAuth token refresh

### 🔒 Production-Ready
- ✅ **Rate Limiting** - Protect APIs from abuse
- ✅ **Error Handling** - Comprehensive error logging and recovery
- ✅ **Security** - JWT authentication, secure credential storage
- ✅ **CORS Support** - Cross-origin resource sharing enabled
- ✅ **Async Operations** - High-performance async/await patterns

---

## 🎬 How It Works

### Lead Capture Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    LEAD CAPTURE SOURCES                      │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  📝 Web Form      📧 Gmail         📱 Instagram              │
│   Submission      Inbox Sync       Comment Scraper           │
│       │               │                   │                   │
│       └───────────────┼───────────────────┘                   │
│                       ▼                                       │
│              ┌─────────────────┐                             │
│              │  Lead Ingestion │                             │
│              │   & Validation  │                             │
│              └────────┬────────┘                             │
│                       │                                       │
│                       ▼                                       │
│              ┌─────────────────┐                             │
│              │  Deduplication  │                             │
│              │  Check (Hash)   │                             │
│              └────────┬────────┘                             │
│                       │                                       │
│                       ▼                                       │
│         ┌────────────────────────────┐                       │
│         │  Contact Info Extraction   │                       │
│         │  (Email, Phone, Company)   │                       │
│         └────────────┬───────────────┘                       │
│                      │                                        │
│                      ▼                                        │
│         ┌────────────────────────────┐                       │
│         │   🤖 Google Gemini LLM     │                       │
│         │   Intent Analysis          │                       │
│         │   - Demo Request?          │                       │
│         │   - Pricing Inquiry?       │                       │
│         │   - Partnership?           │                       │
│         │   - Urgency Level          │                       │
│         │   - Buying Signals         │                       │
│         └────────────┬───────────────┘                       │
│                      │                                        │
│                      ▼                                        │
│         ┌────────────────────────────┐                       │
│         │    Scoring Engine          │                       │
│         │  Base Score + Factors:     │                       │
│         │  - Company Size            │                       │
│         │  - Role/Title              │                       │
│         │  - Project Size            │                       │
│         │  - Timeline                │                       │
│         │  - Intent Boost (+20)      │                       │
│         └────────────┬───────────────┘                       │
│                      │                                        │
│                      ▼                                        │
│         ┌────────────────────────────┐                       │
│         │   Status Classification    │                       │
│         │   • Hot (80-100)           │                       │
│         │   • Warm (60-79)           │                       │
│         │   • Cold (0-59)            │                       │
│         └────────────┬───────────────┘                       │
│                      │                                        │
│                      ▼                                        │
│         ┌────────────────────────────┐                       │
│         │   Save to Database         │                       │
│         │   (Supabase PostgreSQL)    │                       │
│         └────────────┬───────────────┘                       │
│                      │                                        │
│                      ▼                                        │
│         ┌────────────────────────────┐                       │
│         │  Auto Event Creation       │                       │
│         │  • Hot: Email+Call+Meeting │                       │
│         │  • Warm: Email+Call        │                       │
│         │  • Cold: Email             │                       │
│         └────────────┬───────────────┘                       │
│                      │                                        │
│                      ▼                                        │
│         ┌────────────────────────────┐                       │
│         │    Dashboard Update        │                       │
│         │    Real-time UI Refresh    │                       │
│         └────────────────────────────┘                       │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### Detailed Process Explanation

#### 1. **Lead Capture**
- **Form**: User submits contact form on your website
- **Gmail**: System syncs unread emails from inbox (OAuth2)
- **Instagram**: System fetches comments from recent posts (Graph API)

#### 2. **Deduplication**
- Email IDs, comment hashes prevent duplicate processing
- Checks against `processed_emails` and `processed_instagram_comments` tables

#### 3. **Contact Extraction**
- Extracts name, email, phone, company from raw text
- Parses email signatures for additional info
- Uses regex patterns for email/phone detection

#### 4. **LLM Analysis** (Google Gemini)
- Analyzes lead message/comment for:
  - **Intent**: demo_request, pricing_inquiry, partnership, general_inquiry
  - **Urgency**: high, medium, low
  - **Buying Signals**: keywords like "pricing", "demo", "implementation"
  - **Extracted Info**: Additional context from conversation

#### 5. **Scoring** (0-100 points)
- **Base Score**: 50 points
- **Company Factors**:
  - Enterprise (+15), Contractor (+10), Owner (+8)
- **Role Factors**:
  - C-Level (+15), Director/Manager (+10)
- **Project Size**:
  - Large (+15), Medium (+10)
- **Timeline**:
  - Immediate (+15), This Quarter (+10)
- **Intent Boost**:
  - Demo Request (+20), Pricing Inquiry (+15)

#### 6. **Classification**
- **Hot Lead (80-100)**: High priority, immediate follow-up
- **Warm Lead (60-79)**: Good prospect, follow-up within 24h
- **Cold Lead (0-59)**: Low priority, nurture campaign

#### 7. **Event Creation**
- **Hot Leads**: Create email + call + meeting events
- **Warm Leads**: Create email + call events
- **Cold Leads**: Create email event only
- Events stored in `lead_events` table for tracking

#### 8. **Dashboard Display**
- Real-time updates in React frontend
- Summary cards show counts by status
- Sortable, filterable lead table
- Detailed modal view for each lead

---

## 🏗️ Architecture

### System Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                        FRONTEND LAYER                         │
│  ┌────────────────────────────────────────────────────────┐  │
│  │             React + Vite + Tailwind CSS                 │  │
│  │  • Dashboard Page (Lead Summary + Table)                │  │
│  │  • Lead Capture Page (Form Submission)                  │  │
│  │  • Lead Detail Modal (Full Lead View)                   │  │
│  │  • Real-time State Management (React Hooks)             │  │
│  └────────────────────────┬───────────────────────────────┘  │
└────────────────────────────┼──────────────────────────────────┘
                             │ HTTP/REST API
                             ▼
┌──────────────────────────────────────────────────────────────┐
│                       BACKEND LAYER (FastAPI)                 │
│  ┌────────────────────────────────────────────────────────┐  │
│  │                    API Routes                           │  │
│  │  /api/leads      - Lead CRUD operations                │  │
│  │  /api/dashboard  - Dashboard data & search             │  │
│  │  /api/gmail      - Gmail OAuth & sync                  │  │
│  │  /api/instagram  - Instagram sync                      │  │
│  │  /api/events     - Lead event management               │  │
│  └────────────────────────┬───────────────────────────────┘  │
│                            │                                   │
│  ┌────────────────────────┴───────────────────────────────┐  │
│  │               Business Logic Layer                      │  │
│  │  ┌─────────────────────────────────────────────────┐   │  │
│  │  │  LeadQualificationAgent                         │   │  │
│  │  │  - qualify_form_lead()                          │   │  │
│  │  │  - qualify_email_lead()                         │   │  │
│  │  │  - qualify_instagram_lead()                     │   │  │
│  │  └──────────────┬──────────────────────────────────┘   │  │
│  │                 │                                        │  │
│  │  ┌──────────────┴──────────────┬──────────────────┐    │  │
│  │  │  ScoringEngine               │  RuleEngine      │    │  │
│  │  │  - calculate_score()         │  - apply_rules() │    │  │
│  │  └──────────────┬──────────────┴──────────────────┘    │  │
│  │                 │                                        │  │
│  │  ┌──────────────┴────────────────────────────────────┐ │  │
│  │  │              Service Layer                        │ │  │
│  │  │  • LLMService (Gemini API)                        │ │  │
│  │  │  • EmailParser (Gmail API)                        │ │  │
│  │  │  • InstagramService (Graph API)                   │ │  │
│  │  │  • EventService (Event Creation)                  │ │  │
│  │  └──────────────┬────────────────────────────────────┘ │  │
│  └─────────────────┼──────────────────────────────────────┘  │
│                    │                                          │
│  ┌─────────────────┴──────────────────────────────────────┐  │
│  │              Database Layer (Models)                   │  │
│  │  • Lead (ORM Model)                                    │  │
│  │  • LeadEvent (ORM Model)                               │  │
│  │  • Pydantic Schemas (Validation)                       │  │
│  └────────────────────────┬───────────────────────────────┘  │
└────────────────────────────┼──────────────────────────────────┘
                             │ Supabase Client
                             ▼
┌──────────────────────────────────────────────────────────────┐
│                    DATABASE LAYER (Supabase)                  │
│  ┌────────────────────────────────────────────────────────┐  │
│  │              PostgreSQL Tables                          │  │
│  │  • lead_scores (SERIAL id, contact, scores, status)    │  │
│  │  • lead_events (SERIAL id, lead_id, type, metadata)    │  │
│  │  • gmail_tokens (OAuth tokens, refresh tokens)         │  │
│  │  • processed_emails (message_id, processed_at)         │  │
│  │  • processed_instagram_comments (hash, comment_id)     │  │
│  └────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌──────────────────────────────────────────────────────────────┐
│                    EXTERNAL SERVICES                          │
│  ┌────────────────┐  ┌────────────────┐  ┌───────────────┐  │
│  │ Google Gemini  │  │   Gmail API    │  │ Instagram     │  │
│  │   (LLM AI)     │  │   (OAuth2)     │  │  Graph API    │  │
│  └────────────────┘  └────────────────┘  └───────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI 0.104.1 (Python 3.11)
- **Database**: Supabase (PostgreSQL)
- **LLM**: Google Gemini 2.5 Flash
- **Authentication**: JWT, OAuth2 (Gmail)
- **Validation**: Pydantic v2
- **Async**: asyncio, httpx

### Frontend
- **Framework**: React 18.x
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **State Management**: React Hooks (useState, useEffect)
- **HTTP Client**: Axios

### External APIs
- **Gmail API**: Email lead capture
- **Instagram Graph API**: Comment lead capture
- **Google Gemini API**: LLM analysis

### DevOps
- **Package Manager**: pip (Python), npm (Node.js)
- **Environment**: .env configuration
- **Logging**: Custom logger with file/console output
- **Rate Limiting**: Custom middleware

---

## 🔄 Complete Flow

### Flow 1: Form Submission → Lead Creation

```
User Fills Form
      ↓
POST /api/leads/form
      ↓
Validate Input (Pydantic)
      ↓
Create Lead Object (source="form")
      ↓
LeadQualificationAgent.qualify_form_lead()
      ↓
LLMService.analyze() → Gemini AI
      ↓
ScoringEngine.calculate_score()
      ↓
Classify Status (hot/warm/cold)
      ↓
Save to lead_scores table
      ↓
EventService.create_lead_events()
      ↓
Return 201 Created
      ↓
Frontend Updates Dashboard
```

### Flow 2: Gmail Sync → Lead Creation

```
Cron Job / Manual Trigger
      ↓
POST /api/gmail/sync?hours_back=24
      ↓
Check gmail_tokens table
      ↓
Gmail API: Fetch unread emails
      ↓
For each email:
  ├─ Check processed_emails (skip if exists)
  ├─ EmailParser.parse_email()
  ├─ Extract contact info from signature
  ├─ Create lead_data dict (source="email")
  ├─ LeadQualificationAgent.qualify_email_lead()
  ├─ LLM Analysis (intent, urgency)
  ├─ Score calculation
  ├─ Save to lead_scores
  ├─ Mark email as read (optional)
  └─ Store message_id in processed_emails
      ↓
Create events for qualified leads
      ↓
Return {emails_processed: N, leads_created: M}
```

### Flow 3: Instagram Sync → Lead Creation

```
Cron Job / Manual Trigger
      ↓
POST /api/instagram/sync?hours_back=24
      ↓
InstagramService.fetch_and_process_comments()
      ↓
Graph API: GET /me/accounts (Page ID)
      ↓
Graph API: GET /{page_id}?fields=instagram_business_account
      ↓
Graph API: GET /{ig_account}/media (Recent posts)
      ↓
For each post:
  ├─ GET /{media_id}/comments
  ├─ For each comment:
  │   ├─ Calculate comment_hash (SHA256)
  │   ├─ Check processed_instagram_comments
  │   ├─ _is_spam_comment() → Skip if spam
  │   ├─ _is_lead_intent_comment() → Check keywords
  │   └─ Extract email/phone from text
  ├─ Yield lead_data (source="instagram")
      ↓
LeadQualificationAgent.qualify_instagram_lead()
      ↓
LLM Analysis → Score → Status
      ↓
Save to lead_scores
      ↓
Store comment_hash in processed_instagram_comments
      ↓
Create automated events
      ↓
Return {leads_processed: N, leads_created: M}
```

### Flow 4: Dashboard Data Retrieval

```
User Opens Dashboard
      ↓
GET /api/dashboard/summary
      ↓
Query lead_scores table:
  ├─ Count total leads
  ├─ Count by status (hot, warm, cold)
  ├─ Count new leads (last 24h)
  └─ Calculate conversion rate
      ↓
Return summary JSON
      ↓
GET /api/dashboard/leads?limit=50&status=all
      ↓
Query lead_scores with filters
      ↓
Order by created_at DESC
      ↓
Return leads array
      ↓
Frontend renders:
  ├─ Summary Cards (Total, Hot, Warm, Cold)
  ├─ Leads Table (sortable, filterable)
  └─ Detail Modal (on click)
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Supabase Account
- Google Gemini API Key

### 1. Clone & Install

```bash
# Clone repository
cd "D:\Jaii's\Lead Generation Agent"

# Install backend dependencies
pip install -r requirements.txt

# Install frontend dependencies
cd frontend
npm install
cd ..
```

### 2. Configure Environment

Create/update `.env` file:
```env
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_anon_key
SUPABASE_SERVICE_KEY=your_service_key

# Gemini AI
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
LLM_ENABLED=true

# Security
JWT_SECRET_KEY=your_secret_key_here

# Optional: Gmail (see GMAIL_SETUP.md)
GMAIL_ENABLED=false

# Optional: Instagram (see INSTAGRAM_SETUP.md)
INSTAGRAM_ENABLED=false
```

### 3. Create Database Tables

Run in Supabase SQL Editor:
```sql
-- See DATABASE_SCHEMA.sql for complete schema
-- Or follow QUICK_START_GUIDE.md
```

### 4. Run Application

```bash
# Terminal 1: Backend
py -3.11 -m uvicorn app.main:app --reload

# Terminal 2: Frontend
cd frontend
npm run dev
```

### 5. Access Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

---

## 📚 Detailed Setup

### Complete Setup Guides

1. **[QUICK_START_GUIDE.md](QUICK_START_GUIDE.md)** - Combined Gmail + Instagram setup (1 hour)
2. **[GMAIL_SETUP.md](GMAIL_SETUP.md)** - Detailed Gmail OAuth2 configuration (30-45 min)
3. **[INSTAGRAM_SETUP.md](INSTAGRAM_SETUP.md)** - Instagram Graph API setup (15-30 min)
4. **[INSTAGRAM_INTEGRATION.md](INSTAGRAM_INTEGRATION.md)** - Technical implementation details

### Database Setup

Complete SQL schema:
```sql
-- Lead Scores Table
CREATE TABLE lead_scores (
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

-- Lead Events Table
CREATE TABLE lead_events (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER REFERENCES lead_scores(id) ON DELETE CASCADE,
    event_type TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP DEFAULT NOW(),
    created_by TEXT
);

-- Gmail Tables
CREATE TABLE gmail_tokens (
    id SERIAL PRIMARY KEY,
    user_id TEXT UNIQUE NOT NULL,
    access_token TEXT NOT NULL,
    refresh_token TEXT NOT NULL,
    token_expiry TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE processed_emails (
    id SERIAL PRIMARY KEY,
    message_id TEXT UNIQUE NOT NULL,
    processed_at TIMESTAMP DEFAULT NOW()
);

-- Instagram Table
CREATE TABLE processed_instagram_comments (
    id SERIAL PRIMARY KEY,
    comment_hash TEXT UNIQUE NOT NULL,
    comment_id TEXT NOT NULL,
    processed_at TIMESTAMP DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_lead_scores_email ON lead_scores(email);
CREATE INDEX idx_lead_scores_status ON lead_scores(status);
CREATE INDEX idx_lead_scores_source ON lead_scores(source);
CREATE INDEX idx_lead_scores_created_at ON lead_scores(created_at DESC);
CREATE INDEX idx_lead_events_lead_id ON lead_events(lead_id);
CREATE INDEX idx_gmail_tokens_user_id ON gmail_tokens(user_id);
CREATE INDEX idx_processed_emails_message_id ON processed_emails(message_id);
CREATE INDEX idx_processed_instagram_comments_hash ON processed_instagram_comments(comment_hash);
```

---

## 📡 API Documentation

### Lead Management

#### Create Lead from Form
```http
POST /api/leads/form
Content-Type: application/json

{
  "name": "John Doe",
  "email": "john@example.com",
  "company": "Acme Corp",
  "role": "Project Manager",
  "company_type": "contractor",
  "project_size": "large",
  "active_projects": 5,
  "timeline": "immediate",
  "message": "I'm interested in a demo"
}

Response: 201 Created
{
  "id": 1,
  "name": "John Doe",
  "email": "john@example.com",
  "score": 85,
  "status": "hot",
  "llm_confidence": 92,
  "intent_analysis": {
    "intent": "demo_request",
    "urgency": "high",
    "buying_signals": ["demo", "interested"]
  }
}
```

#### Get All Leads
```http
GET /api/dashboard/leads?status=hot&limit=50&offset=0

Response: 200 OK
{
  "leads": [...],
  "total": 42,
  "has_more": false
}
```

#### Search Leads
```http
GET /api/dashboard/leads/search?query=acme

Response: 200 OK
[
  {
    "id": 1,
    "name": "John Doe",
    "company": "Acme Corp",
    ...
  }
]
```

### Dashboard

#### Get Summary
```http
GET /api/dashboard/summary

Response: 200 OK
{
  "total_leads": 150,
  "hot_leads": 25,
  "warm_leads": 50,
  "cold_leads": 75,
  "new_leads_today": 12,
  "conversion_rate": 16.67
}
```

### Gmail Integration

#### Start OAuth Flow
```http
GET /api/gmail/oauth/authorize

Response: 302 Redirect to Google OAuth
```

#### Sync Emails
```http
POST /api/gmail/sync?hours_back=24

Response: 200 OK
{
  "success": true,
  "emails_processed": 15,
  "leads_created": 5,
  "message": "Gmail sync completed successfully"
}
```

#### Check Status
```http
GET /api/gmail/status

Response: 200 OK
{
  "gmail_enabled": true,
  "credentials_configured": true,
  "authorized": true,
  "status": "ready"
}
```

### Instagram Integration

#### Sync Comments
```http
POST /api/instagram/sync?hours_back=24

Response: 200 OK
{
  "success": true,
  "leads_processed": 10,
  "leads_created": 5,
  "message": "Instagram comments processed successfully"
}
```

#### Check Status
```http
GET /api/instagram/status

Response: 200 OK
{
  "instagram_enabled": true,
  "access_token_configured": true,
  "status": "ready"
}
```

---

## 📁 Project Structure

```
D:\Jaii's\Lead Generation Agent/
├── app/
│   ├── __init__.py
│   ├── main.py                          # FastAPI application entry point
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── lead_qualification_agent.py  # Main qualification orchestrator
│   │   ├── rule_engine.py               # Business rules engine
│   │   └── scoring_engine.py            # Lead scoring algorithm
│   ├── api/
│   │   ├── __init__.py
│   │   ├── dashboard.py                 # Dashboard endpoints
│   │   ├── events.py                    # Event management endpoints
│   │   ├── gmail.py                     # Gmail OAuth & sync endpoints
│   │   ├── instagram.py                 # Instagram sync endpoints
│   │   └── leads.py                     # Lead CRUD endpoints
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py                    # Environment configuration
│   │   ├── logger.py                    # Logging setup
│   │   └── security.py                  # JWT & security utils
│   ├── db/
│   │   ├── __init__.py
│   │   ├── models.py                    # ORM models (Lead, LeadEvent)
│   │   ├── schemas.py                   # Pydantic validation schemas
│   │   └── supabase.py                  # Supabase client setup
│   ├── services/
│   │   ├── __init__.py
│   │   ├── email_parser.py              # Gmail email parsing
│   │   ├── event_service.py             # Event creation service
│   │   ├── instagram_service.py         # Instagram Graph API client
│   │   └── llm_service.py               # Google Gemini integration
│   └── utils/
│       ├── __init__.py
│       └── text_utils.py                # Text processing utilities
├── frontend/
│   ├── src/
│   │   ├── App.jsx                      # Main app component
│   │   ├── main.jsx                     # React entry point
│   │   ├── components/
│   │   │   ├── Alert.jsx                # Alert notifications
│   │   │   ├── Button.jsx               # Reusable button
│   │   │   ├── ErrorState.jsx           # Error display
│   │   │   ├── FormInput.jsx            # Form input field
│   │   │   ├── FormSelect.jsx           # Form select dropdown
│   │   │   ├── LeadDetailModal.jsx      # Lead detail popup
│   │   │   ├── LeadsTable.jsx           # Lead data table
│   │   │   ├── LoadingSkeleton.jsx      # Loading state
│   │   │   ├── StatusBadge.jsx          # Status indicator
│   │   │   └── SummaryCard.jsx          # Dashboard summary card
│   │   ├── hooks/
│   │   │   └── useApi.js                # Custom API hook
│   │   ├── pages/
│   │   │   ├── DashboardPage.jsx        # Main dashboard view
│   │   │   └── LeadCapturePage.jsx      # Lead submission form
│   │   ├── services/
│   │   │   └── api.js                   # API service layer
│   │   └── styles/
│   │       └── index.css                # Tailwind styles
│   ├── index.html                       # HTML template
│   ├── package.json                     # Node dependencies
│   ├── tailwind.config.js               # Tailwind configuration
│   └── vite.config.js                   # Vite configuration
├── .env                                  # Environment variables (SECRET!)
├── requirements.txt                     # Python dependencies
├── README.md                            # This file
├── QUICK_START_GUIDE.md                 # Quick setup guide
├── GMAIL_SETUP.md                       # Gmail setup instructions
├── INSTAGRAM_SETUP.md                   # Instagram setup instructions
└── INSTAGRAM_INTEGRATION.md             # Instagram technical docs
```

---

## ⚙️ Configuration

### Environment Variables

#### Required
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_anon_key
SUPABASE_SERVICE_KEY=your_service_key
GEMINI_API_KEY=your_gemini_api_key
JWT_SECRET_KEY=your_secret_key
```

#### Optional - Gmail
```env
GMAIL_ENABLED=true
GMAIL_CLIENT_ID=your_google_client_id
GMAIL_CLIENT_SECRET=your_google_client_secret
GMAIL_MARK_AS_READ=true
```

#### Optional - Instagram
```env
INSTAGRAM_ENABLED=true
INSTAGRAM_ACCESS_TOKEN=your_instagram_token
INSTAGRAM_USER_ID=your_instagram_business_id
```

#### Feature Flags
```env
LLM_ENABLED=true
RATE_LIMIT_ENABLED=true
ENVIRONMENT=development
LOG_LEVEL=INFO
```

### LLM Configuration
```env
LLM_PROVIDER=gemini
GEMINI_MODEL=gemini-2.5-flash
LLM_TEMPERATURE=0.3
LLM_MAX_TOKENS=1000
```

---

## 💡 Usage Examples

### Example 1: Submit Lead via Form

```javascript
// Frontend JavaScript
const submitLead = async (formData) => {
  const response = await fetch('http://localhost:8000/api/leads/form', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      name: formData.name,
      email: formData.email,
      company: formData.company,
      role: formData.role,
      company_type: formData.companyType,
      project_size: formData.projectSize,
      active_projects: parseInt(formData.activeProjects),
      timeline: formData.timeline,
      message: formData.message
    })
  });
  
  const lead = await response.json();
  console.log('Lead created:', lead);
  // Lead Score: 85, Status: hot
};
```

### Example 2: Sync Gmail Leads (Cron Job)

```bash
# Windows Task Scheduler
# Run every 2 hours
powershell.exe -Command "curl -X POST http://localhost:8000/api/gmail/sync?hours_back=3"

# Linux Cron
# Add to crontab: crontab -e
0 */2 * * * curl -X POST http://localhost:8000/api/gmail/sync?hours_back=3
```

### Example 3: Sync Instagram Comments

```bash
# Manual sync (last 24 hours)
curl -X POST "http://localhost:8000/api/instagram/sync?hours_back=24"

# Automated sync (every 4 hours)
0 */4 * * * curl -X POST http://localhost:8000/api/instagram/sync?hours_back=6
```

### Example 4: Search Leads

```javascript
// Search by company name
const searchLeads = async (query) => {
  const response = await fetch(
    `http://localhost:8000/api/dashboard/leads/search?query=${query}`
  );
  const leads = await response.json();
  return leads;
};

// Usage
const acmeLeads = await searchLeads('acme');
```

### Example 5: Filter Hot Leads

```javascript
// Get only hot leads
const getHotLeads = async () => {
  const response = await fetch(
    'http://localhost:8000/api/dashboard/leads?status=hot&limit=50'
  );
  const data = await response.json();
  return data.leads;
};
```

---

## 🐛 Troubleshooting

### Common Issues

#### Backend Won't Start
```bash
# Check Python version
python --version  # Should be 3.11+

# Check if port is in use
netstat -ano | findstr :8000

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

#### Frontend Won't Start
```bash
# Clear npm cache
cd frontend
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

#### Database Connection Error
```
Error: "Failed to connect to Supabase"

Solution:
1. Check SUPABASE_URL in .env
2. Verify SUPABASE_KEY is correct
3. Check internet connection
4. Verify Supabase project is not paused
```

#### Gmail OAuth Not Working
```
Error: "OAuth credentials not configured"

Solution:
1. Verify GMAIL_CLIENT_ID and GMAIL_CLIENT_SECRET in .env
2. Check authorized redirect URIs in Google Cloud Console
3. Ensure Gmail API is enabled
4. Re-run authorization flow
```

#### Instagram Sync Fails
```
Error: "Invalid Access Token"

Solution:
1. Token may have expired (short-lived = 1 hour)
2. Generate new long-lived token (60 days)
3. Or use page token (never expires)
4. Update INSTAGRAM_ACCESS_TOKEN in .env
```

#### No Leads Created
```
Problem: Sync runs but no leads appear

Solution:
1. Check backend logs for errors
2. Verify LLM_ENABLED=true
3. Check GEMINI_API_KEY is valid
4. Ensure lead intent keywords match your use case
5. Lower spam filter threshold temporarily
```

### Debug Mode

Enable detailed logging:
```env
LOG_LEVEL=DEBUG
ENVIRONMENT=development
```

View logs:
```bash
# Backend logs
tail -f logs/lead_agent.log

# Or in terminal output
py -3.11 -m uvicorn app.main:app --reload --log-level debug
```

---

## 🤝 Contributing

### Development Setup

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Make changes and test
4. Commit: `git commit -m 'Add amazing feature'`
5. Push: `git push origin feature/amazing-feature`
6. Open Pull Request

### Code Style
- **Python**: Follow PEP 8, use type hints
- **JavaScript**: Use ES6+, follow Airbnb style guide
- **Commits**: Use conventional commits (feat:, fix:, docs:)

### Testing
```bash
# Run backend tests
pytest

# Run frontend tests
cd frontend
npm test
```

---

## 📄 License

This project is private and proprietary.

---

## 📞 Support

For issues or questions:
1. Check [QUICK_START_GUIDE.md](QUICK_START_GUIDE.md)
2. Review [Troubleshooting](#-troubleshooting) section
3. Check application logs
4. Verify environment variables

---

## 🎯 Roadmap

### Completed ✅
- [x] Form-based lead capture
- [x] Gmail OAuth2 integration
- [x] Instagram comment scraping
- [x] Google Gemini LLM analysis
- [x] Automated lead scoring
- [x] Real-time dashboard
- [x] Event creation workflow
- [x] Deduplication logic

### Planned 🚧
- [ ] WhatsApp Business API integration
- [ ] LinkedIn lead capture
- [ ] SMS notification system
- [ ] Email campaign integration
- [ ] Advanced analytics dashboard
- [ ] Lead assignment & routing
- [ ] CRM integration (HubSpot, Salesforce)
- [ ] Mobile app (React Native)

---

## 🙏 Acknowledgments

- **FastAPI** - Modern web framework
- **React** - UI library
- **Supabase** - Backend as a service
- **Google Gemini** - LLM analysis
- **Tailwind CSS** - Styling framework

---

**Built with ❤️ for Construction Management SaaS**
