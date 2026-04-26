# Facereco — Face Recognition Attendance System

A face-recognition clock-in/clock-out system built with **FastAPI** + **Odoo** + **n8n**.

## How it works

```
Browser (webcam)
  → FastAPI /verify  (face_recognition / dlib — local matching)
      ├─ matched + clock_in  → n8n webhook → Odoo hr.attendance.create
      ├─ matched + clock_out → n8n webhook → Odoo hr.attendance update (check_out)
      └─ not matched         → n8n webhook → Telegram alert with captured photo
```

Employee face encodings are synced from Odoo (`hr.employee.image_1920`) via `POST /refresh-odoo`. Matching happens locally — no frame is sent to Odoo per scan.

## n8n Workflow

Import `n8n/facereco-attendance-logger.json` into your n8n instance.

**Required credentials in n8n:**
| Credential name | Type | Used for |
|---|---|---|
| `Odoo account` | Odoo API | Read attendance, create/update rows |
| `Telegram account` | Telegram API | Send unknown-face alerts with photo |

**Webhook path:** `POST /webhook/facereco-attendance`

## Setup

### Requirements
- Python 3.10+
- Odoo instance with **Employees** + **Attendances** apps
- n8n instance (cloud or self-hosted)
- Telegram bot (create via @BotFather)

### .env
Copy `.env.example` to `.env` and fill in:
```
ODOO_URL=https://your-odoo.odoo.com
ODOO_DB=your-db
ODOO_USER=your@email.com
ODOO_API_KEY=your_odoo_api_key

N8N_ATTENDANCE_WEBHOOK=https://your-n8n/webhook/facereco-attendance
ADMIN_EMAIL=admin@email.com
TELEGRAM_CHAT_ID=123456789

FACE_MATCH_THRESHOLD=0.5
SYNC_TOKEN=any-random-string
```

### Run with Docker (recommended)
```bash
docker build -t facereco .
docker run -d --name facereco -p 8000:8000 --env-file .env facereco
```

### Run locally (Linux / macOS)
```bash
make install
make run
```

### Run locally (Windows)
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install dlib-bin
pip install --no-deps face_recognition face_recognition_models
pip install opencv-python numpy fastapi "uvicorn[standard]" python-multipart python-dotenv requests openpyxl pandas Pillow Jinja2 Click
uvicorn backend.app:app --host 0.0.0.0 --port 8000
```

### Load employee faces from Odoo
After starting, run once to pull all employee photos and build the local face-encoding cache:
```bash
curl -X POST http://localhost:8000/refresh-odoo
```

## API endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/` | Dashboard |
| GET | `/health` | Status + employees loaded |
| POST | `/verify` | Match webcam frame (`image` file + `action` form field) |
| POST | `/refresh-odoo` | Rebuild face cache from Odoo |
| POST | `/sync` | n8n pushes employee list to rebuild cache |

## Dashboard

Open `http://localhost:8000` in a browser. Two buttons:
- **Clock In** — captures a frame, matches face, creates `hr.attendance` row
- **Clock Out** — captures a frame, matches face, stamps `check_out` on the open row

If a face isn't in Odoo, a Telegram message with the captured photo is sent to the admin.
