# Sploink Agent Monitor

Real-time behavioral monitoring for AI agents. Detects loops, drift, and failures
using physics-informed signal processing on semantic embeddings.

## Setup

### Backend

```bash
cd backend
pip install -e .
uvicorn app.main:app --reload --port 8000
```

### Simulator

```bash
cd simulator
pip install aiohttp
python agent.py --scenario all
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# Open http://localhost:3000
```

## Architecture

   ![1776109833189](image/README/1776109833189.png)

## Detection Logic

### Loop Detection — Recurrence Quantification Analysis

Each event is embedded into a semantic vector using sentence-transformers (all-MiniLM-L6-v2).
An NxN recurrence matrix is computed where cell (i,j)=1 if steps i and j visited similar
semantic states (cosine distance < 0.25).

**Recurrence Rate (RR)** = fraction of 1s in the matrix (excluding diagonal).

| RR Range     | Classification |
| ------------ | -------------- |
| < 0.15       | Normal         |
| 0.15 – 0.30 | Light looping  |
| ≥ 0.30      | Confirmed loop |

**Threshold reasoning:** In a forward-progressing task, some revisiting (e.g., re-reading a
file before writing) is expected and normal. The 0.25 epsilon and 0.15 threshold tolerate
this while catching genuine repetitive cycles. Diagonal lines in the recurrence plot
(found via `find_loop_ranges`) confirm sub-sequence repetition beyond noise.

### Drift Detection — Centroid Displacement

Rolling window centroids (window=5) track the center of mass of recent behavior.
Cosine distance between consecutive centroids measures attractor movement through
semantic phase space.

| Displacement | Classification  |
| ------------ | --------------- |
| < 0.20       | Stable          |
| 0.20 – 0.35 | Notable shift   |
| ≥ 0.35      | Confirmed drift |

**Threshold reasoning:** Window=5 balances sensitivity vs. noise. Smaller windows (2-3)
are too reactive to single unusual events. Larger windows (10+) miss sharp transitions.
The bifurcation step is recorded as the index of maximum displacement — this is the
step where the agent's attractor jumped.

### Failure Detection — Lyapunov Divergence + Consecutive Counter

Two complementary signals combined as weighted score (40% consecutive + 35% ratio + 25% Lyapunov):

**1. Consecutive failure counter (local signal)**
Simple but robust. 3+ consecutive failures is abnormal in any functional agent.
Catches rapid cascading failures immediately.

**2. Lyapunov-inspired growth rate (global signal)**
Fits an exponential to the distance-from-success-manifold trajectory.
A positive growth rate = trajectory diverging away from successful states = systemic failure.
Catches slow degradation that the consecutive counter misses: scattered failures
that don't happen consecutively but indicate a system trending toward collapse.

| Signal            | Threshold | Reasoning                                     |
| ----------------- | --------- | --------------------------------------------- |
| Consecutive fails | ≥ 3      | Any agent failing 3x in a row needs attention |
| Failure ratio     | > 40%     | More than 2/5 steps failing is unsustainable  |
| Lyapunov rate     | > 0.05    | Exponential divergence from success manifold  |

## Trade-offs

- **In-memory trajectory store:** Fast O(1) access, lost on restart. Production would
  serialize embedding vectors to the DB as BLOBs.
- **SQLite over Postgres:** Sufficient for assessment scale, zero ops overhead. Trivial
  to swap via the `DB_PATH` constant and `aiosqlite` → `asyncpg`.
- **Synchronous embedding in background task:** Adds latency per event (sentence-transformer
  inference ~5-20ms/event). Production would decouple via a message queue (Redis Streams,
  Kafka) with dedicated embedding workers.
- **all-MiniLM-L6-v2:** 384-dim, 22MB, fast CPU inference, strong general semantic quality.
  Production monitoring of code-generation agents might benefit from a code-specific model
  (e.g., CodeBERT) for higher precision on technical content.
- **O(n²) recurrence matrix:** Quadratic in session length. For sessions > 500 steps,
  use approximate nearest-neighbor search (FAISS) or sub-sample for the RQA computation.

## API Reference

```bash
# Health check
curl http://localhost:8000/health

# Ingest a single event
curl -X POST http://localhost:8000/api/events \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "my-session-001",
    "step": 1,
    "action": "llm_call",
    "input": "Analyze the codebase for security vulnerabilities",
    "output": "Found 3 potential SQL injection points in routes/user.py",
    "metadata": {"status": "success"}
  }'

# List all sessions
curl http://localhost:8000/api/sessions

# Get session detail
curl http://localhost:8000/api/sessions/my-session-001

# Run a specific simulator scenario
cd simulator && python agent.py --scenario loop --steps 25 --delay 0.05

# Run all scenarios concurrently (simulates 4 agent sessions at once)
cd simulator && python agent.py --scenario all --steps 20
```
