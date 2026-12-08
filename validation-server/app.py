from fastapi import FastAPI
from pydantic import BaseModel
import hashlib
import json
from pathlib import Path

app = FastAPI(title="VulnForge Validation Server")
FLAGS_FILE = Path(__file__).parent / "flags.json"

def get_hashed_flags():
    if not FLAGS_FILE.exists():
        return {}
    contents = FLAGS_FILE.read_text(encoding="utf-8-sig")
    if not contents.strip():
        raise ValueError(f"Flags file is empty: {FLAGS_FILE}")
    try:
        return json.loads(contents)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON in flags file {FLAGS_FILE}: {exc}"
        ) from exc

class FlagSubmission(BaseModel):
    box_id: str
    flag: str

@app.post("/check")
def check_flag(submission: FlagSubmission):
    flags = get_hashed_flags()
    box_flags = flags.get(submission.box_id, [])
    if not box_flags:
        return {"valid": False, "message": "No flags found."}
    
    submitted_hash = hashlib.sha256(submission.flag.strip().encode()).hexdigest()
    if submitted_hash in box_flags:
        return {"valid": True}
    return {"valid": False}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
