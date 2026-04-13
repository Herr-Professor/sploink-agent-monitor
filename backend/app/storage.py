import asyncio
import hashlib
import json
import sqlite3
import aiosqlite
from typing import Dict, List, Optional
from collections import defaultdict
from app.models import NormalizedEvent, IncomingEvent, ActionType, EventMetadata, EventStatus

DB_PATH = "agent_monitor.db"

# In-memory session trajectory store: session_id → list of embedding vectors
# This is kept in memory for speed — embeddings are never persisted
trajectory_store: Dict[str, List] = defaultdict(list)

# Deduplication set: set of event_hash strings
seen_events: set = set()

# Reorder buffer: session_id → list of buffered events waiting for ordering
reorder_buffer: Dict[str, List[NormalizedEvent]] = defaultdict(list)

# Step counter per session for duplicate step tracking
step_registry: Dict[str, Dict[int, str]] = defaultdict(dict)  # session_id → {step: event_hash}


def compute_hash(event: IncomingEvent) -> str:
    key = f"{event.session_id}:{event.step}:{event.action}:{(event.input or '')[:50]}"
    return hashlib.md5(key.encode()).hexdigest()


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                timestamp REAL NOT NULL,
                step INTEGER NOT NULL,
                action TEXT NOT NULL,
                input TEXT,
                output TEXT,
                file TEXT,
                status TEXT,
                event_hash TEXT UNIQUE
            )
        """)
        await db.execute("""
            CREATE INDEX IF NOT EXISTS idx_session ON events(session_id)
        """)
        await db.commit()


def normalize_event(raw: IncomingEvent) -> Optional[NormalizedEvent]:
    """Normalize, validate, and deduplicate an incoming event."""
    event_hash = compute_hash(raw)

    # Deduplication
    if event_hash in seen_events:
        return None
    seen_events.add(event_hash)

    # Duplicate step handling — keep latest
    if raw.step in step_registry[raw.session_id]:
        old_hash = step_registry[raw.session_id][raw.step]
        seen_events.discard(old_hash)
    step_registry[raw.session_id][raw.step] = event_hash

    return NormalizedEvent(
        session_id=raw.session_id,
        timestamp=raw.timestamp,
        step=raw.step,
        action=raw.action,
        input=raw.input or "",
        output=raw.output or "",
        metadata=raw.metadata or EventMetadata(),
        event_hash=event_hash,
    )


async def persist_event(event: NormalizedEvent):
    async with aiosqlite.connect(DB_PATH) as db:
        try:
            await db.execute(
                """INSERT OR REPLACE INTO events
                   (session_id, timestamp, step, action, input, output, file, status, event_hash)
                   VALUES (?,?,?,?,?,?,?,?,?)""",
                (
                    event.session_id,
                    event.timestamp,
                    event.step,
                    event.action.value,
                    event.input,
                    event.output,
                    event.metadata.file,
                    event.metadata.status.value,
                    event.event_hash,
                ),
            )
            await db.commit()
        except sqlite3.IntegrityError:
            pass  # duplicate hash, already stored


async def get_session_events(session_id: str) -> List[NormalizedEvent]:
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM events WHERE session_id=? ORDER BY step ASC",
            (session_id,),
        ) as cursor:
            rows = await cursor.fetchall()

    events = []
    for row in rows:
        events.append(NormalizedEvent(
            session_id=row["session_id"],
            timestamp=row["timestamp"],
            step=row["step"],
            action=ActionType(row["action"]),
            input=row["input"] or "",
            output=row["output"] or "",
            metadata=EventMetadata(
                file=row["file"],
                status=EventStatus(row["status"]) if row["status"] else EventStatus.success
            ),
            event_hash=row["event_hash"],
        ))
    return events


async def get_all_session_ids() -> List[str]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT session_id FROM events GROUP BY session_id ORDER BY MIN(timestamp)"
        ) as cursor:
            rows = await cursor.fetchall()
    return [row[0] for row in rows]
