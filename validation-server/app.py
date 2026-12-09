from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import hashlib
import json
from pathlib import Path

app = FastAPI(title="VulnForge Validation Server")
FLAGS_FILE = Path(__file__).parent / "flags.json"

def get_hashed_flags():
    if not FLAGS_FILE.exists(): return {}
    contents = FLAGS_FILE.read_text(encoding="utf-8-sig")
    if not contents.strip(): raise HTTPException(status_code=500, detail="Flags file is empty.")
    try: return json.loads(contents)
    except json.JSONDecodeError as exc: raise HTTPException(status_code=500, detail=f"Invalid flags.json: {exc}")

class FlagSubmission(BaseModel):
    box_id: str
    flag: str

@app.post("/check")
def check_flag(submission: FlagSubmission):
    flags = get_hashed_flags()
    box_flags = flags.get(submission.box_id, [])
    if not box_flags: return {"valid": False, "message": "No flags found.", "total": 0}

    submitted_hash = hashlib.sha256(submission.flag.strip().encode()).hexdigest()
    if submitted_hash in box_flags:
        flag_index = box_flags.index(submitted_hash)
        return {"valid": True, "flag_hash": submitted_hash, "flag_index": flag_index, "total": len(box_flags)}
    return {"valid": False, "total": len(box_flags)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)