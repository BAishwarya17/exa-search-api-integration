"""Portfolio demo: FastAPI facade over Exa Search. Not a deployed production system."""
import os
import hmac
import time
from collections import defaultdict, deque
from typing import Annotated
import httpx
from fastapi import FastAPI, HTTPException, Header, Request
from pydantic import BaseModel, Field

app = FastAPI(title="Search Integration API", version="0.1.0")
_windows = defaultdict(deque)

class SearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=300)
    limit: int = Field(default=5, ge=1, le=10)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/search")
async def search(body: SearchRequest, request: Request, x_client_key: Annotated[str | None, Header()] = None):
    configured = os.getenv("CLIENT_API_KEY")
    if not configured or not x_client_key or not hmac.compare_digest(x_client_key, configured):
        raise HTTPException(401, detail="Invalid client API key")
    client_id = x_client_key  # Per-key rate limiting; don't log credentials.
    now = time.monotonic()
    window = _windows[client_id]
    while window and now - window[0] > 60:
        window.popleft()
    if len(window) >= 30:
        raise HTTPException(429, detail="Rate limit exceeded")
    window.append(now)
    key = os.getenv("EXA_API_KEY")
    if not key:
        raise HTTPException(503, detail="Search backend not configured")
    payload = {"query": body.query, "type": "auto", "numResults": body.limit, "contents": {"highlights": True}}
    for attempt in range(2):
        try:
            async with httpx.AsyncClient(timeout=12.0) as client:
                r = await client.post("https://api.exa.ai/search", headers={"x-api-key": key, "Content-Type": "application/json"}, json=payload)
            if r.status_code == 429:
                raise HTTPException(503, detail="Upstream rate limited")
            if r.status_code >= 500:
                if attempt == 0:
                    continue
                raise HTTPException(502, detail="Upstream unavailable")
            if r.status_code >= 400:
                raise HTTPException(502, detail="Search provider error")
            data = r.json()
            return {"results": [{"title": item.get("title"), "url": item.get("url"), "highlights": item.get("highlights", [])} for item in data.get("results", [])]}
        except httpx.TimeoutException:
            if attempt == 0:
                continue
            raise HTTPException(504, detail="Upstream timeout")
        except httpx.RequestError:
            raise HTTPException(502, detail="Upstream connection failure")
    raise HTTPException(502, detail="Search failure")
