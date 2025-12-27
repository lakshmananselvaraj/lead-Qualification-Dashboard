# Lead Qualification Dashboard - Frontend

Modern SaaS dashboard for AI Lead Qualification Agent built with React + Vite + Tailwind CSS.

## Setup

1. Install dependencies:
```bash
npm install
```

2. Configure environment:
```bash
cp .env.example .env
# Edit .env with your API URL
```

3. Start development server:
```bash
npm run dev
```

4. Build for production:
```bash
npm run build
```

## Features

- **Lead Capture Form**: Construction-specific form with validation
- **Dashboard**: Real-time summary cards and leads table
- **Lead Details**: Modal with full lead information and score breakdown
- **Dark Theme**: Modern dark UI optimized for SaaS
- **Responsive**: Mobile and desktop support
- **API Integration**: Full connection to FastAPI backend

## Tech Stack

- React 18
- Vite
- Tailwind CSS
- React Router DOM

## Project Structure

```
src/
├── pages/
│   ├── LeadCapturePage.jsx
│   └── DashboardPage.jsx
├── components/
│   ├── SummaryCard.jsx
│   ├── LeadsTable.jsx
│   ├── LeadDetailModal.jsx
│   ├── StatusBadge.jsx
│   ├── FormInput.jsx
│   ├── FormSelect.jsx
│   ├── Button.jsx
│   ├── Alert.jsx
│   ├── LoadingSkeleton.jsx
│   └── ErrorState.jsx
├── services/
│   └── api.js
├── hooks/
│   └── useApi.js
└── styles/
    └── index.css
```

## API Endpoints

- `POST /api/leads/form` - Submit new lead
- `GET /api/dashboard/summary` - Get dashboard summary
- `GET /api/dashboard/leads` - Get leads list
- `GET /api/leads/:id` - Get lead details
