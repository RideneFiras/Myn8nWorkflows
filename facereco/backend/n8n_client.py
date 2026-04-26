"""Posts scan results to the n8n attendance-logger webhook."""

import os
import requests


def post_scan_result(payload: dict) -> dict:
    """POST the result to the n8n webhook. Returns {ok, status, body}.

    Never raises — a failing webhook should not break the dashboard flow.
    """
    url = os.environ.get("N8N_ATTENDANCE_WEBHOOK")
    if not url:
        return {"ok": False, "status": None, "body": "N8N_ATTENDANCE_WEBHOOK not set"}
    token = os.environ.get("SYNC_TOKEN", "")
    body = {**payload, "token": token}
    try:
        r = requests.post(url, json=body, timeout=10)
        return {"ok": r.ok, "status": r.status_code, "body": r.text[:200]}
    except Exception as e:
        return {"ok": False, "status": None, "body": str(e)}
