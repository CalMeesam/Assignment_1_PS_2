# Device Config Notification API

Monitors devices for configuration changes (`config_changed` flag) and triggers
JSON notifications via REST endpoints or a real-time Server-Sent Events (SSE) stream.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11+ |
| Framework | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy (async) |
| Migration | Alembic |
| Real-time | Server-Sent Events (SSE) |
| DB Driver | asyncpg |
| Config | python-dotenv + pydantic-settings |

---

## File Structure

```
deviceConfigNotification/
├── app/
│   ├── main.py                          # FastAPI entry point
│   ├── config.py                        # Environment settings
│   ├── database.py                      # Async engine + session
│   ├── models/device.py                 # SQLAlchemy model
│   ├── schemas/device.py                # Pydantic schemas
│   ├── repository/device_repository.py  # DB queries
│   ├── services/notification_service.py # Core business logic
│   └── routers/device_router.py         # API endpoints
├── alembic/env.py                       # Async migration setup
├── simulate_batch_job.py                # Test script
├── alembic.ini
├── requirements.txt
└── .env
```

---

## Setup Instructions

### 1. Clone / Create the project

```bash
git clone <your-repo-url>
cd deviceConfigNotification
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

Edit `.env`:
```
DATABASE_URL=postgresql+asyncpg://postgres:yourpassword@localhost:5432/device_config_db
POLL_INTERVAL_SECONDS=5
APP_ENV=development
```

### 5. Create the database

```bash
# In psql or pgAdmin
CREATE DATABASE device_config_db;
```

### 6. Run migrations (or let FastAPI auto-create tables on startup)

```bash
alembic revision --autogenerate -m "create devices table"
alembic upgrade head
```

### 7. Run the API

```bash
uvicorn app.main:app --reload
```

API docs available at: `http://localhost:8000/docs`

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/deviceConfigNotification/notifications` | Get all pending notifications (REST) |
| POST | `/deviceConfigNotification/notifications/acknowledge` | Fetch + reset config_changed flag |
| GET | `/deviceConfigNotification/notifications/stream` | Real-time SSE stream |
| POST | `/deviceConfigNotification/devices` | Create a device |
| GET | `/deviceConfigNotification/devices` | List all devices |
| GET | `/deviceConfigNotification/devices/{id}` | Get device by ID |
| PATCH | `/deviceConfigNotification/devices/{id}` | Update device (simulate batch job) |
| DELETE | `/deviceConfigNotification/devices/{id}` | Delete device |
| GET | `/health` | Health check |

---

## Testing the Notification Flow

### Terminal 1 — Run API
```bash
uvicorn app.main:app --reload
```

### Terminal 2 — Simulate batch job
```bash
python simulate_batch_job.py
```

### Terminal 3 — Watch SSE stream
```bash
curl -N http://localhost:8000/deviceConfigNotification/notifications/stream
```

### Or poll via REST
```bash
curl http://localhost:8000/deviceConfigNotification/notifications
```

---

## Sample Notification JSON

```json
{
  "event": "CONFIG_CHANGED",
  "device_id": 3,
  "device_ip": "10.0.0.5",
  "device_details": "Firewall - DMZ",
  "message": "Configuration change detected on device 10.0.0.5 at 2024-06-01T10:23:45+00:00",
  "config_changed": true
}
```

---

## Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit: Device Config Notification API"
git remote add origin https://github.com/<your-username>/deviceConfigNotification.git
git branch -M main
git push -u origin main
```
