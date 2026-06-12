# ARIC 360 – Compliance Intelligence Platform

> AI-powered regulatory compliance monitoring for Indian financial institutions

## Quick Start

### Step 1 – Run Setup (First Time Only)
```
Double-click: setup.bat
```

### Step 2 – Launch Platform
```
Double-click: start.bat
```

**Login credentials (demo data):**
| Role | Email | Password |
|------|-------|----------|
| Admin | admin@abcbank.com | admin123 |
| CCO (Compliance Officer) | cco@abcbank.com | cco123 |
| Reviewer | reviewer@abcbank.com | review123 |
| Auditor | auditor@abcbank.com | audit123 |

---

## Platform Overview

ARIC 360 monitors RBI, SEBI, and IRDAI websites 24/7. When a new circular is detected, Gemini AI reads it, extracts all compliance obligations, generates MAPs (Mandatory Action Plans), and sends email notifications to the responsible departments.

### Workflow
```
Regulatory Portal (RBI/SEBI/IRDAI)
        ↓ (Celery Scheduler – every 1 hour)
New Circular Detected
        ↓ (PDF Download + Text Extraction)
Gemini AI Reads Circular
        ↓ (MAP Generation)
Compliance Tasks Created → Email to Department Heads
        ↓ (Department uploads evidence)
AI Validates Evidence → PASS / PARTIAL / FAIL
        ↓ (MAP marked Completed)
Audit Pack PDF Generated → Auditor Review
```

---

## Sidebar Modules

| Module | Description |
|--------|-------------|
| **Command Center** | Full dashboard with live stats, compliance score, risk heatmap |
| **Regulatory Intel** | Monitor RBI/SEBI/IRDAI scheduler status and portal health |
| **Circular Watch** | Searchable list of all detected circulars |
| **Change Alerts** | AI-detected changes between old and new circular versions |
| **Diff Tracker** | Line-by-line diff view of circular changes |
| **Conflicts** | Circulars that contradict each other – AI recommendations |
| **Upload Circular** | Manually upload a PDF for AI processing |
| **Process Files** | Bulk processing queue for historical circulars |
| **MAPs Dashboard** | All Mandatory Action Plans with filter and status |
| **My Tasks** | Department user's personal task list with evidence upload |
| **Evidence Hub** | All uploaded evidence files with AI validation status |
| **Validation Results** | Detailed Gemini AI reasoning for each validation |
| **Risk Heatmap** | Matrix view of risk × timeline |
| **Penalty Risk** | Financial exposure if MAPs are not completed |
| **Branch Compliance** | Region and branch-wise compliance scores |
| **Analytics** | Charts and trend data |
| **Reports** | Generate compliance reports (PDF/Excel) |
| **Audit Pack** | Complete audit-ready PDF for regulators |
| **Departments** | Manage department emails and info |
| **Users & Roles** | Invite users, assign roles |
| **Settings** | Configure Gemini API key, SMTP, scheduler |

---

## Backend API

Once `start.bat` runs, the API is available at:
- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc
- **Health Check**: http://127.0.0.1:8000/api/health

### Key Endpoints
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/auth/login` | POST | JWT authentication |
| `/api/dashboard/stats` | GET | Dashboard statistics |
| `/api/circulars/upload` | POST | Upload circular PDF |
| `/api/circulars/{id}/process` | POST | AI process circular |
| `/api/maps/` | GET | List all MAPs (filterable) |
| `/api/evidence/upload` | POST | Upload evidence file |
| `/api/evidence/{id}/validate` | POST | AI validate evidence |
| `/api/reports/compliance-summary` | GET | Full compliance report |
| `/api/admin/seed` | POST | Seed demo data |
| `/api/admin/chat` | POST | AI chatbot query |

---

## Configuration (backend/.env)

```ini
# Required for AI features
GEMINI_API_KEY=your_key_from_aistudio.google.com

# Required for email notifications
SMTP_USER=your_gmail@gmail.com
SMTP_PASSWORD=your_gmail_app_password

# Department notification emails
DEPT_EMAIL_COMPLIANCE=compliance@yourbank.com
DEPT_EMAIL_RISK=risk@yourbank.com
DEPT_EMAIL_IT=it@yourbank.com
DEPT_EMAIL_OPERATIONS=operations@yourbank.com
DEPT_EMAIL_HR=hr@yourbank.com
```

> **Gmail App Password**: Go to Google Account → Security → 2-Step Verification → App Passwords

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| Frontend | HTML5, CSS3 (Glassmorphism), Vanilla JS |
| Backend | Python 3.11, FastAPI, SQLAlchemy |
| Database | SQLite (local) / PostgreSQL (production) |
| AI | Google Gemini 1.5 Flash |
| Scheduler | Celery + Celery Beat |
| Message Broker | Redis |
| PDF Processing | PyMuPDF |
| Web Scraping | BeautifulSoup4 + Requests |
| Auth | JWT (python-jose) + bcrypt |

---

## File Structure

```
aric360/
├── setup.bat              ← First-time setup
├── start.bat              ← Launch platform
├── start-scheduler.bat    ← Launch Celery workers
│
├── frontend/
│   ├── index.html         ← Login page
│   ├── dashboard.html     ← Command Center
│   ├── maps.html          ← MAPs Dashboard
│   ├── regulatory.html    ← Regulatory Intelligence
│   ├── [18 more pages]
│   ├── css/style.css      ← Global design system
│   └── js/
│       ├── sidebar.js     ← Shared navigation
│       └── api.js         ← Backend API client
│
├── backend/
│   ├── main.py            ← FastAPI entry point
│   ├── models.py          ← SQLAlchemy database models
│   ├── schemas.py         ← Pydantic validation schemas
│   ├── database.py        ← DB connection
│   ├── ai_processor.py    ← Gemini AI integration
│   ├── scraper.py         ← RBI/SEBI/IRDAI web scraper
│   ├── email_sender.py    ← SMTP email notifications
│   ├── scheduler.py       ← Celery tasks
│   ├── pdf_processor.py   ← PDF text extraction
│   ├── requirements.txt
│   ├── .env.example
│   └── routers/
│       ├── auth.py
│       ├── dashboard.py
│       ├── circulars.py
│       ├── maps.py
│       ├── tasks.py
│       ├── evidence.py
│       ├── reports.py
│       └── admin.py
```
