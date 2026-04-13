from fastapi import APIRouter, BackgroundTasks
from app.models import IncomingEvent
from app.storage import normalize_event, persist_event, trajectory_store
from app.embedder import embed_event

router = APIRouter()


@router.post("/events", status_code=202)
async def ingest_event(event: IncomingEvent, background_tasks: BackgroundTasks):
    """
    Ingest a single agent event.

    Handles:
    - Missing/partial fields (defaults applied in model validators)
    - Duplicates (deduplicated by hash)
    - Out-of-order events (stored by step number, sorted on read)
    - High-frequency bursts (async background processing)
    """
    normalized = normalize_event(event)
    if normalized is None:
        return {"status": "duplicate", "message": "Event already seen"}

    # Background: persist to DB and update trajectory
    background_tasks.add_task(_process_event, normalized)
    return {"status": "accepted", "session_id": normalized.session_id, "step": normalized.step}


async def _process_event(event):
    await persist_event(event)
    vec = embed_event(event)
    trajectory_store[event.session_id].append(vec)
