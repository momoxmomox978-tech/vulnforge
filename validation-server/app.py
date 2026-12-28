from __future__ import annotations

import hashlib
import hmac
import json
import re
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="VulnForge Validation Server", version="1.2.1")
FLAGS_FILE = Path(__file__).parent / "flags.json"
BOX_ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")


def get_hashed_flags() -> dict[str, list[str]]:
    """Load and validate the server-side flag hash map."""
    if not FLAGS_FILE.is_file():
        raise HTTPException(status_code=500, detail="Flags file is missing.")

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

    return validated


class FlagSubmission(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    box_id: str = Field(min_length=1, max_length=64, pattern=r"^[a-z0-9][a-z0-9-]*$")
    flag: str = Field(min_length=1, max_length=512)


@app.get("/health")
def health() -> dict[str, str]:
    # Also validate the configuration so deployment checks catch a broken flags file.
    get_hashed_flags()
    return {"status": "ok", "service": "vulnforge-validation"}


@app.post("/check")
def check_flag(submission: FlagSubmission) -> dict[str, int | bool | str]:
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
