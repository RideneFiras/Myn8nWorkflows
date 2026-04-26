"""One-shot: push the Excel export + a test row (me) into Odoo hr.employee.

Reads the exported xlsx, skips rows whose image_1920 cell was Excel-truncated,
creates/updates hr.employee rows via XML-RPC, and adds one test row using
`zouriga.png` so the face-matching flow has a real target.

Run once:
    python import_employees.py
"""

import base64
import os
from pathlib import Path

import openpyxl
from dotenv import load_dotenv

from backend.odoo_client import OdooClient, OdooConfig

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

EXCEL_PATH = ROOT / "Employé (hr.employee) (2).xlsx"
TEST_PHOTO_PATH = ROOT / "zouriga.png"
TEST_NAME = "FIRAS RIDENE (test)"
TEST_EMAIL = "firas@zyga.ai"

TRUNCATED_MARKER = "Le contenu de cette cellule"


def read_rows() -> list[dict]:
    wb = openpyxl.load_workbook(EXCEL_PATH, data_only=True)
    ws = wb.active
    headers = [c.value for c in ws[1]]
    rows = []
    for r in range(2, ws.max_row + 1):
        d = {h: ws.cell(row=r, column=i + 1).value for i, h in enumerate(headers)}
        rows.append(d)
    return rows


def main() -> None:
    cfg = OdooConfig.from_env()
    client = OdooClient(cfg)

    rows = read_rows()
    print(f"Excel rows: {len(rows)}")

    created, updated, skipped_truncated = 0, 0, 0

    for row in rows:
        name = (row.get("name") or "").strip()
        if not name:
            continue
        img = row.get("image_1920") or ""
        if isinstance(img, str) and img.startswith(TRUNCATED_MARKER):
            # Excel truncated this photo on export — skip image only, still create row
            img = ""
            skipped_truncated += 1

        existing = client.execute(
            "hr.employee", "search_read", [[["name", "=", name]]], {"fields": ["id"], "limit": 1}
        )
        vals = {"name": name}
        if row.get("work_email"):
            vals["work_email"] = row["work_email"]
        if row.get("work_phone"):
            vals["work_phone"] = str(row["work_phone"])
        if img:
            vals["image_1920"] = img  # already base64 in the export

        if existing:
            client.execute("hr.employee", "write", [[existing[0]["id"]], vals])
            updated += 1
            print(f"  updated: {name} (id={existing[0]['id']})")
        else:
            new_id = client.execute("hr.employee", "create", [vals])
            created += 1
            print(f"  created: {name} (id={new_id})")

    # Test row with my photo
    with open(TEST_PHOTO_PATH, "rb") as f:
        zouriga_b64 = base64.b64encode(f.read()).decode("ascii")

    test_existing = client.execute(
        "hr.employee", "search_read", [[["name", "=", TEST_NAME]]],
        {"fields": ["id"], "limit": 1},
    )
    test_vals = {
        "name": TEST_NAME,
        "work_email": TEST_EMAIL,
        "image_1920": zouriga_b64,
    }
    if test_existing:
        client.execute("hr.employee", "write", [[test_existing[0]["id"]], test_vals])
        print(f"test row updated: {TEST_NAME} (id={test_existing[0]['id']})")
    else:
        tid = client.execute("hr.employee", "create", [test_vals])
        print(f"test row created: {TEST_NAME} (id={tid})")

    print(
        f"\nDone. created={created} updated={updated} "
        f"skipped_truncated_photos={skipped_truncated}"
    )


if __name__ == "__main__":
    main()
