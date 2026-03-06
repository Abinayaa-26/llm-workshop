"""
FastAPI Backend - Knowledge Drift Detector (Ollama only, no API key)
"""
import os
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from drift_engine import detect_drift
from formatter import TYPE_EMOJI

app = FastAPI(title="Knowledge Drift Detector")
FRONTEND_DIR = os.path.join(os.path.dirname(__file__), "frontend")


class DetectRequest(BaseModel):
    old_document: str
    new_document: str


@app.post("/api/detect")
def api_detect(req: DetectRequest):
    if not req.old_document.strip():
        raise HTTPException(status_code=400, detail="Old document is empty.")
    if not req.new_document.strip():
        raise HTTPException(status_code=400, detail="New document is empty.")
    try:
        report = detect_drift(req.old_document, req.new_document)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    items = [{"type": i.type, "emoji": TYPE_EMOJI.get(i.type.upper(), "▪️"), "old_text": i.old_text, "new_text": i.new_text, "impact": i.impact, "action_needed": i.action_needed} for i in report.items]
    return {"summary": report.summary, "items": items, "success": True}


@app.get("/api/health")
def health():
    return {"status": "ok"}


if os.path.exists(FRONTEND_DIR):
    app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
