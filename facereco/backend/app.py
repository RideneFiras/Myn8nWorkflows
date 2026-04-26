"""FastAPI backend for the face-recognition attendance dashboard.

Endpoints:
  GET  /              -> dashboard HTML
  GET  /health        -> {ok: true, employees_loaded: N}
  POST /verify        -> match a webcam frame, fire n8n webhook, return result
  POST /sync          -> n8n pushes employee photos here to rebuild the cache
  POST /refresh-odoo  -> admin pull: re-sync directly from Odoo via XML-RPC
"""

import base64
import datetime as dt
import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.requests import Request
from starlette.middleware.cors import CORSMiddleware

# Load .env from the project root (one level up from this file)
ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

import sys
sys.path.insert(0, str(ROOT))
import facereco  # noqa: E402
from backend.n8n_client import post_scan_result  # noqa: E402
from backend.odoo_client import OdooClient, OdooConfig  # noqa: E402

THRESHOLD = float(os.environ.get("FACE_MATCH_THRESHOLD", "0.6"))
SYNC_TOKEN = os.environ.get("SYNC_TOKEN", "")

app = FastAPI(title="Facereco Attendance")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.mount("/static", StaticFiles(directory=str(Path(__file__).parent / "static")), name="static")
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request):
    return templates.TemplateResponse(request, "index.html")


@app.get("/health")
def health():
    encs, _, _ = facereco.load_encodings()
    return {
        "ok": True,
        "employees_loaded": len(encs),
        "threshold": THRESHOLD,
        "odoo_url": os.environ.get("ODOO_URL"),
        "n8n_webhook_set": bool(os.environ.get("N8N_ATTENDANCE_WEBHOOK")),
    }


@app.post("/verify")
async def verify(
    image: UploadFile = File(...),
    action: str = Form("clock_in"),
):
    """Accept a webcam frame, match, fire webhook, return result.

    action: "clock_in" (default) or "clock_out"
    """
    if action not in ("clock_in", "clock_out"):
        return JSONResponse({"ok": False, "error": f"invalid action: {action}"}, status_code=400)
    data = await image.read()
    try:
        result = facereco.verify_bytes(data, threshold=THRESHOLD)
    except ValueError as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=400)

    # Odoo expects 'YYYY-MM-DD HH:MM:SS' (no timezone suffix) in its datetime fields.
    now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")

    # Pre-check the employee's current state so we don't fire a webhook that will error.
    state: str = "ok"
    open_check_in: str | None = None
    if result["matched"] and result["employee_id"]:
        try:
            client = OdooClient(OdooConfig.from_env())
            open_row = client.get_open_attendance(result["employee_id"])
            if action == "clock_in" and open_row:
                state = "already_clocked_in"
                open_check_in = open_row.get("check_in")
            elif action == "clock_out" and not open_row:
                state = "not_clocked_in"
        except Exception as e:
            print(f"state pre-check failed (will forward anyway): {e}")

    # If the action is invalid, do not call n8n — return to the UI for display.
    if state != "ok":
        return {
            "ok": True,
            "result": result,
            "state": state,
            "open_check_in": open_check_in,
            "webhook": {"ok": False, "status": None, "body": f"skipped: {state}"},
            "timestamp": now_iso,
        }

    payload = {
        "action": action,
        "matched": bool(result["matched"]),
        "employee_id": result["employee_id"],
        "employee_name": result["name"] if result["matched"] else None,
        "distance": result["distance"],
        "timestamp": now_iso,
        "admin_email": os.environ.get("ADMIN_EMAIL", ""),
        "telegram_chat_id": os.environ.get("TELEGRAM_CHAT_ID", ""),
    }
    # Include the captured frame only for unknown-face alerts so the admin can see who it was.
    if not result["matched"]:
        import base64 as _b64
        payload["image_b64"] = _b64.b64encode(data).decode("ascii")
    webhook = post_scan_result(payload)
    return {
        "ok": True,
        "result": result,
        "state": "ok",
        "webhook": webhook,
        "timestamp": now_iso,
    }


@app.post("/sync")
async def sync(request: Request):
    """n8n pushes the full employee list here. Body shape:
    { "token": "...", "employees": [{"id": 1, "name": "A", "image_1920": "<b64>"}, ...] }
    """
    body = await request.json()
    if SYNC_TOKEN and body.get("token") != SYNC_TOKEN:
        raise HTTPException(401, "bad token")
    employees = body.get("employees") or []
    records = []
    for e in employees:
        img_b64 = e.get("image_1920")
        if not img_b64:
            continue
        try:
            records.append(
                {
                    "name": e.get("name"),
                    "employee_id": e.get("id"),
                    "image_bytes": base64.b64decode(img_b64),
                }
            )
        except Exception as err:
            print(f"decode fail for {e.get('name')}: {err}")
    n = facereco.replace_all_encodings(records)
    return {"ok": True, "received": len(employees), "encoded": n}


@app.post("/refresh-odoo")
def refresh_odoo():
    """Pull employees directly from Odoo via XML-RPC and rebuild the cache."""
    try:
        cfg = OdooConfig.from_env()
        client = OdooClient(cfg)
        raw = client.list_employees_with_photos()
        records = [
            {"name": r["name"], "employee_id": r["id"], "image_bytes": r["image_bytes"]}
            for r in raw
        ]
        n = facereco.replace_all_encodings(records)
        return {"ok": True, "fetched": len(records), "encoded": n}
    except Exception as e:
        return JSONResponse({"ok": False, "error": str(e)}, status_code=500)
