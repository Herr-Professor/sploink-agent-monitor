from fastapi import APIRouter, HTTPException
from typing import List
import asyncio
import logging
from functools import partial
from app.models import SessionSummary, SessionDetail
from app.storage import get_all_session_ids, get_session_events
from app.detection.scorer import build_session_summary

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/sessions", response_model=List[SessionSummary])
async def list_sessions():
    """Return summary of all sessions."""
    session_ids = await get_all_session_ids()
    summaries = []
    loop = asyncio.get_event_loop()
    for sid in session_ids:
        events = await get_session_events(sid)
        try:
            summary = await loop.run_in_executor(None, partial(build_session_summary, sid, events))
        except Exception as e:
            logger.exception("Failed to build summary for session %s: %s", sid, e)
            raise HTTPException(status_code=500, detail=str(e))
        summaries.append(SessionSummary(**{k: v for k, v in summary.items() if k not in ("events", "recurrence_rate", "drift_score", "divergence_score", "insights")}))
    return summaries


@router.get("/sessions/{session_id}", response_model=SessionDetail)
async def get_session(session_id: str):
    """Return full detail for a single session including event timeline."""
    events = await get_session_events(session_id)
    if not events:
        raise HTTPException(status_code=404, detail=f"Session {session_id} not found")
    loop = asyncio.get_event_loop()
    summary = await loop.run_in_executor(None, partial(build_session_summary, session_id, events))
    return SessionDetail(**summary, events=events)
