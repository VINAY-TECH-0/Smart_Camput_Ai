# Smart Campus AI 🏫✨

A premium, production-ready, modular web application designed for campus administration and AI-driven support. Built using **Streamlit**, **SQLAlchemy**, **MySQL** (with SQLite fallback), and **Generative AI** (Gemini/OpenAI).

The interface is styled using a modern **Glassmorphism UI** concept inspired by Stripe, Vercel, and Linear, providing beautiful layouts, glowing gradients, soft borders, and interactive transitions.

---

## Technical Stack

- **Frontend**: Streamlit, custom CSS, `streamlit-option-menu`, `streamlit-extras`, `streamlit-card`, `streamlit-lottie`.
- **Database / ORM**: MySQL, SQLAlchemy ORM, sqlite3 (graceful local fallback).
- **Authentication**: Custom session-level authentication with secure password hashing (`bcrypt`).
- **AI Integrations**: Direct API endpoints (no versioning clashes) for Google Gemini and OpenAI (campus Q&A, syllabus help, timetables).
- **Data & Charts**: Pandas, Plotly (for transparent-bg mesh-themed charts).

---

## Directory Structure

```
Smart_Campus_AI/
├── app.py                     # Main application entry point and session router
├── requirements.txt           # Project python dependencies
├── .env                       # Environment credentials (ignored in git)
├── .env.example               # Template for environment credentials
├── README.md                  # Installation and running instructions
├── config.py                  # Environment and system configuration
├── database.py                # Database connection, engines, and session helper
├── auth.py                    # Session auth, role permissions, and utility wrappers
├── models.py                  # SQLAlchemy ORM declarations
├── utils.py                   # Custom UI styling components, helpers, and alerts
│
├── assets/
│   ├── logo.png               # Custom AI campus logo
│   ├── background.jpg         # Premium dashboard background mesh gradient
│   └── style.css              # Custom CSS rules for glassmorphism styling
│
├── pages/
│   ├── Dashboard.py           # Metrics, recent logs, quick actions, & monthly summaries
│   ├── Students.py            # Student search, CRUD, pagination, and CSV Export
│   ├── Faculty.py             # Faculty search, CRUD, and designations
│   ├── Attendance.py          # Daily attendance sheet, status charts, and monthly report
│   ├── AI_Assistant.py        # Streamlit chatbot interface for campus queries & documents
│   ├── Analytics.py           # Deep Plotly dashboard (enrollments, departments, ratios)
│   └── Settings.py            # User profile, theme settings, API key management, and DB status
│
├── components/
│   ├── navbar.py              # Visual sub-headers and status bars
│   ├── sidebar.py             # Main glassmorphism sidebar (option-menu wrapper)
│   ├── cards.py               # Reusable styled UI cards & KPI components
│   └── charts.py              # Wrap Plotly configurations for uniform rendering
│
├── services/
│   ├── ai_service.py          # LLM integrations (Gemini, OpenAI)
│   ├── database_service.py    # Common DB transactions & CRUD handlers
│   └── auth_service.py        # Password hashing and registration transactions
│
└── sql/
    └── smart_campus.sql       # MySQL schema export
```

---

## Core Features

1. **Secure Authentication & Roles**:
   - Tab-based Login and Register forms.
   - Password strength checker and email validation.
   - Credentials stored using high-entropy `bcrypt` hashes.
   - Role-based visibility for administrators, faculty, and students.
2. **Interactive KPI Dashboard**:
   - Floating glass KPI cards tracking student population, faculty rosters, and average attendance rates.
   - Side-by-side transaction log feeds tracking real-time operations.
3. **Student & Faculty CRUD Directory**:
   - Filter, paginated grids, and full adding/editing/deletion.
   - Export filtered directories directly to CSV.
4. **Attendance Marking & Reports**:
   - Daily attendance sheets grouped by department.
   - Stacked daily status trends (Present/Absent/Late ratio charts).
5. **AI Campus Assistant (Gemini & OpenAI)**:
   - Dynamic prompt templates: General Campus Q&A, Homework help, Faculty outline helper.
   - Document Summarizer: Summarize uploaded text/notes into bullet points.
   - Timetable Suggestion: Generates formatted weekly study schedules.
   - Persistent, session-bound chatbot history.
6. **Deep Analytics**:
   - Interactive Plotly figures showing student growth, faculty-to-student ratios, and status breakdowns.
7. **Database Status & Key Management**:
   - Displays table counts and database engine indicators.
   - Overwrite LLM keys at runtime using the settings panel.

---

## Database Portability (SQLite Fallback)

To make verifying and testing this application extremely easy without requiring a running MySQL server, the app is built with a **graceful SQLite fallback**.
- It reads the database configurations in `.env`.
- If the connection fails (no active MySQL host or bad password), the app prints a warning and automatically instantiates a local SQLite file named `smart_campus.db` in the root folder, running tables migrations automatically.
- Seeding: If the database (MySQL or SQLite) is brand new/empty, the app automatically pre-populates the tables with 9 students, 4 faculty members, and a week of random attendance records. The charts and dashboard work **immediately** on first load!

---

## Local Installation

### 1. Clone the project and navigate inside
```bash
cd Smart_Campus_AI
```

### 2. Create and activate a Virtual Environment
**macOS/Linux**:
```bash
python3 -m venv venv
source venv/bin/activate
```
**Windows**:
```cmd
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Create and Configure `.env`
Copy `.env.example` to `.env` and fill in your keys:
```bash
cp .env.example .env
```
*(If you do not have a running MySQL host, the application will automatically create and use `smart_campus.db` via SQLite fallback).*

### 5. Launch the Application
```bash
streamlit run app.py
```

---

## Deployment Instructions

### Streamlit Community Cloud
1. Push the code to a public GitHub repository.
2. Log in to [Streamlit Share](https://share.streamlit.io/).
3. Connect your repository and select `app.py` as the entry file.
4. (Optional) Put your `GOOGLE_API_KEY` or `OPENAI_API_KEY` in the App Secrets section.

### Render / Railway / Azure
1. Deploy as a Python web service.
2. Set the build command to `pip install -r requirements.txt`.
3. Set the start command to `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`.
4. Configure environment variables in the dashboard settings.
