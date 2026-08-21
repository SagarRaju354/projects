# 🧠 CogniPlan AI — Smart Adaptive Study Planner

**CogniPlan AI** is an intelligent, full-stack Python study planning application designed to maximize learning efficiency, prevent burnout, and ensure long-term retention.

---

## ✨ Key Features

- **🎯 AI-Powered Curriculum Decomposition**:
  - Decomposes high-level goals, raw notes, or uploaded PDF syllabi into structured, digestible 30–90 minute study blocks.
  - Automatically balances cognitive load across available days while respecting designated rest days.
- **🧠 SuperMemo SM-2 Spaced Repetition**:
  - Integrates scientific active recall intervals (Days 1, 3, 7, 14, 30).
  - Interactive flip-card review with self-assessment (Again, Hard, Good, Easy) dynamically updates review schedules.
- **⚡ 1-Click Adaptive Re-balancing**:
  - Missed a day or fell behind? One-click rebalancing redistributes unfinished work across remaining days based on cognitive capacity without breaking locked milestones.
- **⏱️ Integrated Focus / Pomodoro Timer**:
  - Multi-mode focus timer (25m Pomodoro, 45m Deep Work, 60m Intensive) with real-time active recall note logging.
- **📝 AI Quiz Arena & Knowledge Checks**:
  - Generates multi-choice active recall quizzes for any syllabus topic.
  - Automatically calculates test scores and updates mastery tracking.
- **📊 Interactive Analytics & Heatmaps**:
  - Real-time Plotly charts: Topic mastery scores, daily study hours logged vs target, and workload distribution.
- **📅 Google & Apple Calendar (.ics) Export**:
  - Export your entire personalized timetable to `.ics` format to sync directly with Google Calendar, Outlook, or Apple Calendar.
- **🔌 Dual AI Engine**:
  - Works with **Google Gemini** or **OpenAI** API keys.
  - Features an intelligent **100% offline rule-based heuristic engine** so the application functions completely without external API keys.
- **💻 Dual Interface**:
  - Modern Streamlit Web UI + Fast Rich Terminal CLI.

---

## 🚀 Quick Start

### 1. Installation

Ensure you have Python 3.10+ installed:

```powershell
pip install -r requirements.txt
```

### 2. Launch the Streamlit Web Application

```powershell
streamlit run app.py
```

Open your browser to `http://localhost:8501`.

### 3. (Optional) Run the CLI Terminal Interface

```powershell
python cli.py
```

---

## 🛠️ Configuration & API Keys

You can add your Google Gemini or OpenAI API keys inside the **⚙️ Settings** tab in the web UI, or set them as environment variables:

```powershell
$env:GEMINI_API_KEY="your_gemini_api_key_here"
$env:OPENAI_API_KEY="your_openai_api_key_here"
```

*Note: If no API key is provided, CogniPlan automatically switches to its built-in Smart Heuristic Offline Engine.*

---

## 🧪 Running Automated Tests

Run the test suite with `pytest`:

```powershell
pytest tests/ -v
```

---

## 📂 Project Architecture

```
ai-study-planner/
├── app.py                      # Main Streamlit web application entrypoint
├── cli.py                      # Terminal CLI interface using Rich
├── config.py                   # App configuration & environment settings
├── requirements.txt            # Project dependencies
├── core/
│   ├── database.py             # SQLite DB connection & session manager
│   ├── models.py               # SQLAlchemy ORM models
│   └── schemas.py              # Pydantic data validation schemas
├── engine/
│   ├── ai_client.py            # Unified Gemini / OpenAI / Heuristic AI client
│   ├── planner.py              # Core scheduling engine & timetable generator
│   ├── spaced_repetition.py    # SuperMemo SM-2 retention algorithm
│   ├── rebalancer.py           # Adaptive replanning engine
│   ├── parser.py               # PDF and text syllabus parser
│   ├── quiz_generator.py       # Active recall quiz & flashcard engine
│   └── exporter.py             # iCalendar (.ics) and Markdown export
├── ui/
│   ├── styles.py               # Custom CSS themes & card layouts
│   ├── components.py           # Reusable UI widgets & metric cards
│   └── views/
│       ├── generator_view.py   # AI Study Plan generator view
│       ├── dashboard_view.py   # Daily study timetable & Pomodoro timer
│       ├── flashcards_view.py  # Spaced repetition flashcards & SM-2 review
│       ├── quiz_view.py        # AI quiz arena & grading
│       ├── analytics_view.py   # Topic mastery & velocity charts
│       └── settings_view.py    # API keys, plan management & .ics export
└── tests/
    ├── test_planner.py         # Unit tests for scheduling logic
    ├── test_spaced_rep.py      # Unit tests for SM-2 intervals
    ├── test_rebalancer.py      # Unit tests for adaptive rescheduling
    └── test_database.py        # Unit tests for DB models & quizzes
```
