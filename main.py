import os, json, hashlib
from fastapi import FastAPI, Request
from pydantic import BaseModel, Field
from typing import Any, Dict

app = FastAPI(title="Mini Fingerprint")

# keep your salt secret; set via Render env var later
SALT = os.getenv("FP_SALT", "dev-only-salt-change-me")

class Traits(BaseModel):
    # loose model: accept arbitrary fields
    __root__: Dict[str, Any] = Field(default_factory=dict)

def stable_json_dumps(obj: Dict[str, Any]) -> str:
    # sort keys for stability; ensure consistent separators
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

@app.post("/fp")
async def fingerprint(traits: Traits, request: Request):
    # normalize -> stringify -> salt -> hash
    normalized = traits.__root__
    payload = stable_json_dumps(normalized)
    fp = sha256_hex(SALT + "|" + payload)
    # (optional) log basic info for learning
    # print(request.client.host, fp)
    return {"fp": fp}

@app.get("/")
def home():
    # serve the simple demo page
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()
