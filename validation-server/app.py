from __future__ import annotations

import hashlib
import hmac
import json
import re
import threading
import time
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="VulnForge Validation Server", version="1.2.1")
FLAGS_FILE = Path(__file__).parent / "flags.json"
BOX_ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")

# Simple in-memory brute-force protection for /check.
RATE_LIMIT_MAX_ATTEMPTS = 30
RATE_LIMIT_WINDOW_SECONDS = 60.0
_attempts: dict[str, list[float]] = {}
_attempts_lock = threading.Lock()

# Cache the parsed flag map keyed by (mtime_ns, size) so the file is not
# re-read and re-validated on every single request.
_flags_cache: dict[str, Any] = {"key": None, "value": None}
_flags_lock = threading.Lock()


def get_hashed_flags() -> dict[str, list[str]]:
    """Load and validate the server-side flag hash map."""
    if not FLAGS_FILE.is_file():
        raise HTTPException(status_code=500, detail="Flags file is missing.")

    try:
        stat = FLAGS_FILE.stat()
        cache_key = (stat.st_mtime_ns, stat.st_size)
    except OSError as exc:
        raise HTTPException(status_code=500, detail="Flags file is unreadable or invalid.") from exc

    with _flags_lock:
        if _flags_cache["key"] == cache_key and _flags_cache["value"] is not None:
            return _flags_cache["value"]

    try:
        data: Any = json.loads(FLAGS_FILE.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=500, detail="Flags file is unreadable or invalid.") from exc

    if not isinstance(data, dict) or not data:
        raise HTTPException(status_code=500, detail="Flags file must contain a non-empty object.")

    validated: dict[str, list[str]] = {}
    for box_id, hashes in data.items():
        if not isinstance(box_id, str) or not BOX_ID_PATTERN.fullmatch(box_id):
            raise HTTPException(status_code=500, detail="Flags file contains an invalid box ID.")
        if not isinstance(hashes, list) or not hashes:
            raise HTTPException(status_code=500, detail=f"Invalid flag list for {box_id}.")
        if any(
            not isinstance(value, str)
            or len(value) != 64
            or any(char not in "0123456789abcdef" for char in value)
            for value in hashes
        ):
            raise HTTPException(status_code=500, detail=f"Invalid SHA-256 entry for {box_id}.")
        if len(set(hashes)) != len(hashes):
            raise HTTPException(status_code=500, detail=f"Duplicate flag hash for {box_id}.")
        validated[box_id] = hashes

    with _flags_lock:
        _flags_cache["key"] = cache_key
        _flags_cache["value"] = validated
    return validated


class FlagSubmission(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    box_id: str = Field(min_length=1, max_length=64, pattern=r"^[a-z0-9][a-z0-9-]{0,63}$")
    flag: str = Field(min_length=1, max_length=512)


@app.get("/health")
def health() -> dict[str, str]:
    # Also validate the configuration so deployment checks catch a broken flags file.
    get_hashed_flags()
    return {"status": "ok", "service": "vulnforge-validation"}


def _rate_limit(request: Request | None) -> None:
    """Reject clients that send too many flag submissions in a short window."""
    if request is None:
        return
    client = request.client.host if request.client else "unknown"
    now = time.monotonic()
    cutoff = now - RATE_LIMIT_WINDOW_SECONDS
    with _attempts_lock:
        recent = [t for t in _attempts.get(client, []) if t > cutoff]
        if len(recent) >= RATE_LIMIT_MAX_ATTEMPTS:
            _attempts[client] = recent
            raise HTTPException(status_code=429, detail="Too many attempts. Try again later.")
        recent.append(now)
        _attempts[client] = recent


@app.post("/check")
def check_flag(submission: FlagSubmission, request: Request = None) -> dict[str, int | bool | str]:
    _rate_limit(request)
    flags = get_hashed_flags()
    box_flags = flags.get(submission.box_id)
    if box_flags is None:
        return {"valid": False, "message": "Unknown target.", "total": 0}

    submitted_hash = hashlib.sha256(submission.flag.encode("utf-8")).hexdigest()
    for index, expected_hash in enumerate(box_flags):
        if hmac.compare_digest(submitted_hash, expected_hash):
            # Never return the submitted hash or any server-side secret.
            return {"valid": True, "flag_index": index, "total": len(box_flags)}

    return {"valid": False, "total": len(box_flags)}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
