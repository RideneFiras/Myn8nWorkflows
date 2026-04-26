"""Face recognition library.

Pure functions — no CLI, no menus. Consumers (FastAPI backend, import scripts)
import from this module.

Stores encodings in `encodings.pkl` as a fallback cache when no live Odoo sync
is available.
"""

import os
import pickle
from typing import Iterable

import numpy as np

STORAGE_FILE = os.path.join(os.path.dirname(__file__), "encodings.pkl")


def _import_face_recognition():
    try:
        import face_recognition  # type: ignore
        return face_recognition
    except Exception as e:
        raise RuntimeError(
            "face_recognition is not installed. See README (note: dlib required)."
        ) from e


def load_encodings() -> tuple[list[np.ndarray], list[str], list[int | None]]:
    """Return (encodings, names, employee_ids). employee_ids is parallel and may hold None."""
    if not os.path.exists(STORAGE_FILE):
        return [], [], []
    try:
        with open(STORAGE_FILE, "rb") as f:
            data = pickle.load(f)
        encs = data.get("encodings", [])
        names = data.get("names", [])
        ids = data.get("employee_ids", [None] * len(encs))
        # back-compat: old files had only encodings + names
        if len(ids) != len(encs):
            ids = [None] * len(encs)
        return encs, names, ids
    except Exception as e:
        print(f"Error loading storage file: {e}")
        return [], [], []


def save_encodings(
    encodings: list[np.ndarray],
    names: list[str],
    employee_ids: list[int | None] | None = None,
) -> None:
    if employee_ids is None:
        employee_ids = [None] * len(encodings)
    try:
        with open(STORAGE_FILE, "wb") as f:
            pickle.dump(
                {"encodings": encodings, "names": names, "employee_ids": employee_ids}, f
            )
    except Exception as e:
        print(f"Error saving storage file: {e}")


def encode_from_bytes(image_bytes: bytes) -> np.ndarray:
    """Compute a single face encoding from raw image bytes.

    Raises ValueError if zero or >1 faces are detected.
    """
    import io
    from PIL import Image

    face_recognition = _import_face_recognition()
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    image = np.array(img)
    locations = face_recognition.face_locations(image)
    if len(locations) == 0:
        raise ValueError("No face detected.")
    if len(locations) > 1:
        raise ValueError("Multiple faces detected. Provide an image with exactly one face.")
    encodings = face_recognition.face_encodings(image, locations)
    if not encodings:
        raise ValueError("Failed to compute face encoding.")
    return encodings[0]


def find_best_match(
    query_encoding: np.ndarray,
    encodings: Iterable[np.ndarray],
    names: list[str],
    employee_ids: list[int | None],
    threshold: float = 0.6,
) -> dict:
    """Compare a query encoding to the stored ones and return the best match.

    Returns a dict: {matched, name, employee_id, distance}
    - matched is True only when best distance <= threshold.
    """
    face_recognition = _import_face_recognition()
    enc_list = list(encodings)
    if not enc_list:
        return {"matched": False, "name": None, "employee_id": None, "distance": None}
    distances = face_recognition.face_distance(enc_list, query_encoding)
    idx = int(np.argmin(distances))
    best = float(distances[idx])
    return {
        "matched": best <= threshold,
        "name": names[idx],
        "employee_id": employee_ids[idx] if idx < len(employee_ids) else None,
        "distance": best,
    }


def verify_bytes(image_bytes: bytes, threshold: float = 0.6) -> dict:
    """High-level: encode image bytes and match against stored encodings."""
    encoding = encode_from_bytes(image_bytes)
    encs, names, ids = load_encodings()
    return find_best_match(encoding, encs, names, ids, threshold=threshold)


def replace_all_encodings(
    records: list[dict],
) -> int:
    """Rebuild the entire encoding cache from a list of {name, employee_id, image_bytes}.

    Returns the number of successfully-encoded records. Rows with no/multiple
    faces are skipped with a printed warning.
    """
    new_encs: list[np.ndarray] = []
    new_names: list[str] = []
    new_ids: list[int | None] = []
    for r in records:
        try:
            enc = encode_from_bytes(r["image_bytes"])
        except Exception as e:
            print(f"skip {r.get('name')!r}: {e}")
            continue
        new_encs.append(enc)
        new_names.append(r["name"])
        new_ids.append(r.get("employee_id"))
    save_encodings(new_encs, new_names, new_ids)
    return len(new_encs)
