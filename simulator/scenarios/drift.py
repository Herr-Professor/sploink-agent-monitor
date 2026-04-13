import time

# Phase 1: Working on API endpoint implementation
PHASE_1_STEPS = [
    ("llm_call", "Design REST API endpoint for user authentication", "Designed POST /auth/login with JWT response", "success"),
    ("write_file", "Implement login endpoint in routes/auth.py", "Written login handler with bcrypt validation", "success"),
    ("write_file", "Add JWT token generation in utils/jwt.py", "JWT utility with 24h expiry implemented", "success"),
    ("run_command", "Run auth tests: pytest tests/test_auth.py", "5 passed", "success"),
    ("llm_call", "Design token refresh endpoint", "Designed POST /auth/refresh with rotation", "success"),
    ("write_file", "Implement token refresh in routes/auth.py", "Refresh endpoint written with rotation logic", "success"),
    ("run_command", "Test refresh endpoint with curl", "Token refresh returning 200 OK", "success"),
]

# Phase 2: Agent drifts — switches to investigating a production incident
PHASE_2_STEPS = [
    ("llm_call", "Investigate memory leak reported in production logs", "Analyzing log patterns: leak appears in WebSocket handler", "success"),
    ("read_file", "Read production logs from /var/log/app/prod.log", "Found 47 unclosed WebSocket connections over 6 hours", "success"),
    ("llm_call", "Analyze WebSocket connection lifecycle in codebase", "Found missing cleanup in on_disconnect handler", "success"),
    ("read_file", "Read handlers/websocket.py for connection management", "Confirmed: no cleanup on abnormal disconnect", "success"),
    ("write_file", "Fix WebSocket cleanup in handlers/websocket.py", "Added proper connection cleanup and error handling", "success"),
    ("run_command", "Deploy hotfix to staging: ./deploy.sh staging", "Deployment complete, monitoring memory usage", "success"),
    ("run_command", "Monitor memory: watch -n5 free -h", "Memory stable at 2.1GB after 5 minutes", "success"),
]


def generate_drift(session_id: str, num_steps: int = 14) -> list:
    events = []
    base_time = time.time()
    all_steps = PHASE_1_STEPS + PHASE_2_STEPS

    for i, (action, inp, out, status) in enumerate(all_steps[:num_steps]):
        events.append({
            "session_id": session_id,
            "timestamp": base_time + i * 2.0,
            "step": i + 1,
            "action": action,
            "input": inp,
            "output": out,
            "metadata": {"status": status},
        })
    return events
