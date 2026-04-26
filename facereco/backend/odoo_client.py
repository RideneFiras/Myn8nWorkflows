"""Thin XML-RPC wrapper for Odoo.

Used for the optional direct-pull path. When unavailable (e.g. API key not
authorised), FastAPI falls back to the encoding cache and the n8n push sync.
"""

import base64
import os
import xmlrpc.client
from dataclasses import dataclass


@dataclass
class OdooConfig:
    url: str
    db: str
    user: str
    api_key: str

    @classmethod
    def from_env(cls) -> "OdooConfig":
        return cls(
            url=os.environ["ODOO_URL"].rstrip("/"),
            db=os.environ["ODOO_DB"],
            user=os.environ["ODOO_USER"],
            api_key=os.environ["ODOO_API_KEY"],
        )


class OdooClient:
    def __init__(self, cfg: OdooConfig):
        self.cfg = cfg
        self._uid: int | None = None
        self._models: xmlrpc.client.ServerProxy | None = None

    def _auth(self) -> int:
        if self._uid:
            return self._uid
        common = xmlrpc.client.ServerProxy(f"{self.cfg.url}/xmlrpc/2/common")
        uid = common.authenticate(self.cfg.db, self.cfg.user, self.cfg.api_key, {})
        if not uid:
            raise RuntimeError(
                "Odoo authentication failed. Check ODOO_DB, ODOO_USER, ODOO_API_KEY."
            )
        self._uid = uid
        self._models = xmlrpc.client.ServerProxy(f"{self.cfg.url}/xmlrpc/2/object")
        return uid

    def execute(self, model: str, method: str, args: list, kwargs: dict | None = None):
        uid = self._auth()
        assert self._models is not None
        return self._models.execute_kw(
            self.cfg.db, uid, self.cfg.api_key, model, method, args, kwargs or {}
        )

    def list_employees_with_photos(self) -> list[dict]:
        """Return [{id, name, image_bytes}] for employees with a photo set."""
        rows = self.execute(
            "hr.employee",
            "search_read",
            [[]],
            {"fields": ["id", "name", "image_1920"]},
        )
        out = []
        for r in rows:
            img_b64 = r.get("image_1920")
            if not img_b64:
                continue
            try:
                out.append(
                    {
                        "id": r["id"],
                        "name": r["name"],
                        "image_bytes": base64.b64decode(img_b64),
                    }
                )
            except Exception as e:
                print(f"decode fail for {r.get('name')}: {e}")
        return out

    def create_attendance(self, employee_id: int, check_in_iso: str) -> int:
        """Create an hr.attendance check-in row. Returns the new record id."""
        return self.execute(
            "hr.attendance",
            "create",
            [{"employee_id": employee_id, "check_in": check_in_iso}],
        )

    def get_open_attendance(self, employee_id: int) -> dict | None:
        """Return the latest open (check_out=False) attendance row for an employee, or None."""
        rows = self.execute(
            "hr.attendance",
            "search_read",
            [[["employee_id", "=", employee_id], ["check_out", "=", False]]],
            {"fields": ["id", "check_in"], "limit": 1, "order": "check_in desc"},
        )
        return rows[0] if rows else None
