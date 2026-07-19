# 🏟️ ArenaMind — AI-Powered Smart Stadium Assistant

**FIFA World Cup 2026 · Generative-AI Stadium Operations Platform**

ArenaMind is a modular Python platform that helps fans, volunteers, organizers, and
security teams navigate, monitor, and manage a World Cup stadium in real time, using
Google Gemini for conversational AI and decision support, YOLOv8/OpenCV for crowd
intelligence, and a full set of role-based dashboards.

> **Design principle:** every AI/ML feature degrades gracefully. No `GEMINI_API_KEY`?
> The chatbot and decision-support engine fall back to a built-in rule-based responder.
> No `ultralytics`/YOLOv8 installed or `USE_YOLO=false`? Crowd detection automatically
> uses an OpenCV HOG pedestrian detector instead. The app is always fully runnable,
> online or offline, with or without API keys.

---

## ✨ Features

| # | Feature | Where |
|---|---|---|
| 1 | AI Stadium Assistant (Gemini chatbot, FAQs, emergency guidance) | `ai/chatbot.py`, Fan/Volunteer dashboards |
| 2 | Smart Navigation (shortest path, accessible routes, washroom/exit/parking finder) | `routes/navigation.py` |
| 3 | Crowd Intelligence (YOLOv8/OpenCV density detection, heatmaps) | `utils/crowd_detection.py`, Organizer dashboard |
| 4 | Real-Time Decision Support (risk scoring + AI briefing) | `ai/decision_support.py` |
| 5 | Multilingual Assistant (EN/HI/ES/FR/AR) | `ai/translator.py` |
| 6 | Accessibility Assistant (voice I/O, high-contrast, large font, wheelchair routing) | `utils/voice.py`, `app.py` |
| 7 | Transportation Intelligence (parking, shuttles, traffic, rideshare) | `utils/transportation.py` |
| 8 | Sustainability Dashboard (waste/water/energy/carbon + AI tips) | `utils/sustainability.py`, `dashboards/sustainability_dashboard.py` |
| 9 | Volunteer Dashboard (tasks, incident reporting, chat, navigation) | `dashboards/volunteer_dashboard.py` |
| 10 | Organizer Dashboard (live status, alerts, occupancy, analytics) | `dashboards/organizer_dashboard.py` |
| 11 | Emergency Management (AI evacuation plans & announcements) | Organizer dashboard → Emergency tab |
| 12 | Analytics Dashboard (Plotly trends, heatmaps, response times) | `dashboards/analytics_dashboard.py` |
| 13 | AI Report Generator (PDF via reportlab) | `ai/report_generator.py` |
| 14 | Authentication (admin/organizer/volunteer/fan roles) | `auth.py` |
| 15 | SQLite database (7 tables) | `database.py` |

---

## 🧱 Tech Stack

Python 3.12 · Streamlit · FastAPI · Google Gemini API · OpenCV · YOLOv8 (optional) ·
Pandas · NumPy · Plotly · SQLite · LangChain-style retrieval · FAISS (optional) ·
gTTS / ElevenLabs (optional) · Deep Translator · Folium · NetworkX

---

## 📁 Project Structure

```
ArenaMind/
├── app.py                   # Streamlit entry point (auth + role routing)
├── config.py                # Central settings (reads .env)
├── database.py               # SQLite schema + CRUD helpers
├── models.py                 # Shared dataclasses
├── auth.py                   # Registration / login / password hashing
├── ai/
│   ├── gemini_client.py      # Gemini wrapper w/ offline fallback
│   ├── chatbot.py             # Retrieval + conversational assistant
│   ├── decision_support.py   # Real-time risk scoring + AI briefing
│   ├── translator.py         # Multilingual translation
│   └── report_generator.py   # PDF report builder
├── api/
│   └── main.py                # FastAPI backend (REST API)
├── dashboards/
│   ├── fan_dashboard.py
│   ├── volunteer_dashboard.py
│   ├── organizer_dashboard.py
│   ├── analytics_dashboard.py
│   └── sustainability_dashboard.py
├── routes/
│   └── navigation.py          # NetworkX graph + Folium map
├── utils/
│   ├── crowd_detection.py    # YOLOv8 / OpenCV HOG
│   ├── voice.py               # gTTS / ElevenLabs TTS
│   ├── transportation.py
│   ├── sustainability.py
│   ├── helpers.py
│   └── logger.py
├── data/                      # SQLite DB, sample CSV, logs
├── reports/                   # Generated PDF reports
├── tests/                     # pytest suite
├── requirements.txt
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── .github/workflows/ci.yml
```

---

## 🚀 Quick Start (local)

```bash
# 1. Clone / unzip the project, then:
cd ArenaMind
python3.12 -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment (optional — app runs fine with all blanks)
cp .env.example .env
# edit .env and add GEMINI_API_KEY for live AI, etc.

# 4. Run the Streamlit app
streamlit run app.py
```

Open http://localhost:8501 in your browser.

### Demo accounts (auto-seeded on first run)

| Username | Password | Role |
|---|---|---|
| `admin` | `Admin@123` | admin |
| `organizer1` | `Organizer@123` | organizer |
| `volunteer1` | `Volunteer@123` | volunteer |
| `fan1` | `Fan@123` | fan |

### Run the FastAPI backend (optional, separate process)

```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

Interactive API docs: http://localhost:8000/docs

---

## 🐳 Docker

```bash
docker compose up --build
```

This starts both the Streamlit UI (port `8501`) and the FastAPI backend (port `8000`),
sharing the same SQLite database via a mounted `./data` volume.

---

## 🧪 Running Tests

```bash
pytest -v
```

Tests cover auth, database CRUD, navigation/routing, decision-support risk scoring,
crowd detection, translation, chatbot fallback behavior, and all FastAPI endpoints —
all run against an isolated temporary SQLite database, and all pass with **no API
keys configured** (Gemini and YOLO fall back automatically).

CI runs the same suite automatically on every push via `.github/workflows/ci.yml`.

---

## ⚙️ Configuration Reference (`.env`)

| Variable | Default | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | *(blank)* | Enables live Gemini chat/decision-support. Falls back to rule-based responses if blank. |
| `GEMINI_MODEL` | `gemini-1.5-flash` | Gemini model name |
| `USE_ELEVENLABS` / `ELEVENLABS_API_KEY` | `false` / blank | Optional higher-quality TTS; gTTS is used by default |
| `USE_YOLO` / `YOLO_WEIGHTS` | `false` / `yolov8n.pt` | Enable real YOLOv8 crowd detection (requires `ultralytics`) |
| `STADIUM_CAPACITY` | `80000` | Used for stadium-wide occupancy metrics |
| `SECRET_KEY` | dev default | Change this in production |
| `API_HOST` / `API_PORT` | `0.0.0.0` / `8000` | FastAPI bind address |
| `LOG_LEVEL` | `INFO` | Logging verbosity |

---

## 🔒 Security Notes for Production

- Replace `SECRET_KEY` with a securely generated random value.
- Put the app behind HTTPS/TLS (e.g. via a reverse proxy such as nginx or a managed load balancer).
- Restrict FastAPI CORS (`allow_origins=["*"]` in `api/main.py`) to known origins.
- Move from SQLite to a managed database (PostgreSQL) for multi-instance / high-concurrency deployments.
- Rotate the demo account passwords or disable seeding in production (`database._seed_if_empty`).

---

## 📄 License

Provided as a hackathon / portfolio reference implementation. Adapt freely for your event.
