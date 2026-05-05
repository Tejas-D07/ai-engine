from __future__ import annotations

import os
import sys
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE_DIR = Path(__file__).resolve().parent
AI_DIR = BASE_DIR / "ai-engine"
sys.path.insert(0, str(AI_DIR))

from conversation_memory import ConversationMemory  # noqa: E402
from prompt_engine import PromptEngine  # noqa: E402


class LeadCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    phone: str = Field(min_length=7, max_length=32)
    preferred_language: Optional[str] = Field(default=None, max_length=32)


class LeadCreateResponse(BaseModel):
    lead_id: str


class ChatRequest(BaseModel):
    lead_id: Optional[str] = None
    message: str = Field(min_length=1, max_length=3000)
    prior_call_summary: Optional[str] = Field(default=None, max_length=2000)


class ConnectRMRequest(BaseModel):
    lead_id: str
    lead_name: Optional[str] = None
    lead_phone: Optional[str] = None
    score: Optional[str] = None  # Hot/Warm/Cold
    summary: Optional[str] = None


class ConnectRMResponse(BaseModel):
    rm_name: str
    rm_phone: Optional[str] = None
    rm_whatsapp_e164: Optional[str] = None
    whatsapp_link: Optional[str] = None


@dataclass
class LeadSession:
    memory: ConversationMemory
    created_at_ms: int


def _now_ms() -> int:
    return int(time.time() * 1000)


def _sanitize_wa_number(raw: Optional[str]) -> Optional[str]:
    if not raw:
        return None
    s = raw.strip()
    if s.startswith("+"):
        s = s[1:]
    s = "".join(ch for ch in s if ch.isdigit())
    return s or None


def _wa_link(number_e164_or_digits: Optional[str], text: str) -> Optional[str]:
    digits = _sanitize_wa_number(number_e164_or_digits)
    if not digits:
        return None
    from urllib.parse import quote

    return f"https://wa.me/{digits}?text={quote(text)}"


def _load_rm_directory() -> list[dict[str, Any]]:
    """
    Provide RMs via env:
      RM_DIRECTORY_JSON='[{"name":"RM A","phone":"+9199...","whatsapp":"+9199..."}]'
    """
    import json

    raw = os.getenv("RM_DIRECTORY_JSON", "").strip()
    if not raw:
        return []
    try:
        data = json.loads(raw)
        if not isinstance(data, list):
            return []
        out: list[dict[str, Any]] = []
        for item in data:
            if not isinstance(item, dict):
                continue
            name = str(item.get("name") or "").strip()
            if not name:
                continue
            out.append(
                {
                    "name": name,
                    "phone": str(item.get("phone") or "").strip() or None,
                    "whatsapp": str(item.get("whatsapp") or "").strip() or None,
                }
            )
        return out
    except Exception:
        return []


app = FastAPI(title="VaniPulse AI", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("CORS_ORIGIN", "*")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = PromptEngine()
lead_sessions: Dict[str, LeadSession] = {}
leads: Dict[str, Dict[str, Any]] = {}
rm_rr_index = 0


@app.get("/api/health")
def health() -> dict:
    return {"ok": True, "ts": _now_ms()}


@app.post("/api/lead", response_model=LeadCreateResponse)
def create_lead(req: LeadCreateRequest) -> LeadCreateResponse:
    lead_id = f"LEAD_{uuid.uuid4().hex[:8].upper()}"
    leads[lead_id] = {
        "lead_id": lead_id,
        "name": req.name.strip(),
        "phone": req.phone.strip(),
        "preferred_language": (req.preferred_language or "").strip() or None,
        "created_at_ms": _now_ms(),
    }
    lead_sessions[lead_id] = LeadSession(memory=ConversationMemory(), created_at_ms=_now_ms())
    return LeadCreateResponse(lead_id=lead_id)


@app.post("/api/chat")
def chat(req: ChatRequest) -> dict:
    lead_id = (req.lead_id or "").strip() or f"LEAD_{uuid.uuid4().hex[:8].upper()}"
    session = lead_sessions.get(lead_id)
    if not session:
        session = LeadSession(memory=ConversationMemory(), created_at_ms=_now_ms())
        lead_sessions[lead_id] = session

    result = engine.process_turn(
        lead_id=lead_id,
        user_input=req.message,
        memory=session.memory,
        prior_call_summary=req.prior_call_summary,
    )
    result["ts"] = _now_ms()
    return result


@app.post("/api/connect-rm", response_model=ConnectRMResponse)
def connect_rm(req: ConnectRMRequest) -> ConnectRMResponse:
    global rm_rr_index

    directory = _load_rm_directory()
    if not directory:
        raise HTTPException(
            status_code=400,
            detail="RM directory not configured. Set RM_DIRECTORY_JSON env var.",
        )

    rm = directory[rm_rr_index % len(directory)]
    rm_rr_index += 1

    lead = leads.get(req.lead_id, {})
    lead_name = (req.lead_name or lead.get("name") or "Lead").strip()
    lead_phone = (req.lead_phone or lead.get("phone") or "").strip()
    score = (req.score or "").strip()
    summary = (req.summary or "").strip()

    msg = (
        "VaniPulse AI handoff\n"
        f"- Lead: {lead_name}\n"
        f"- Phone: {lead_phone}\n"
        f"- Score: {score}\n"
        f"- Summary: {summary}\n"
    ).strip()

    rm_wa = rm.get("whatsapp") or rm.get("phone")
    link = _wa_link(rm_wa, msg)

    return ConnectRMResponse(
        rm_name=rm["name"],
        rm_phone=rm.get("phone"),
        rm_whatsapp_e164=rm_wa,
        whatsapp_link=link,
    )


# --- Static frontend (after building /web) ---
dist_dir = BASE_DIR / "web" / "dist"
if dist_dir.exists():
    app.mount("/", StaticFiles(directory=str(dist_dir), html=True), name="static")


@app.get("/{full_path:path}")
def spa_fallback(full_path: str):
    index = dist_dir / "index.html"
    if dist_dir.exists() and index.exists():
        return FileResponse(str(index))
    raise HTTPException(status_code=404, detail="Frontend not built yet. Build the web app in /web.")

