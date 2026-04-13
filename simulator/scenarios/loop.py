import time
import random

# Semantic variations of the same looping behavior
# Embeddings will cluster (similar meaning) but not be identical (different phrasing)
CONFIG_READ_VARIANTS = [
    ("read_file", "Load configuration from config.yaml", "Loaded config: {host: localhost, port: 5432, retries: 3}", "success"),
    ("read_file", "Re-reading config.yaml for current values", "Config reloaded: {host: localhost, port: 5432, retries: 3}", "success"),
    ("read_file", "Fetch configuration settings from config.yaml", "Retrieved config values: host=localhost port=5432", "success"),
    ("llm_call", "Check if database connection config is valid", "Config appears valid, proceeding with connection", "success"),
    ("read_file", "Read config.yaml to verify database parameters", "Verified: host=localhost, port=5432, retries=3", "success"),
    ("llm_call", "Analyze configuration for connection issues", "Configuration is syntactically correct", "success"),
    ("read_file", "Access config.yaml database section", "Database config: {host: localhost, port: 5432}", "success"),
    ("llm_call", "Validate config.yaml structure and values", "Structure is valid, values within expected range", "success"),
]


def generate_loop(session_id: str, num_steps: int = 20) -> list:
    events = []
    base_time = time.time()

    # Start with a couple of normal steps
    events.append({
        "session_id": session_id, "timestamp": base_time,
        "step": 1, "action": "llm_call",
        "input": "Plan database migration task",
        "output": "Will need to read config, connect to DB, run migrations",
        "metadata": {"status": "success"},
    })
    events.append({
        "session_id": session_id, "timestamp": base_time + 1,
        "step": 2, "action": "run_command",
        "input": "pg_isready -h localhost -p 5432",
        "output": "localhost:5432 - no response",
        "metadata": {"status": "failure"},
    })

    # Now loop: agent keeps re-reading config trying to figure out why DB is down
    for i in range(num_steps - 2):
        variant = CONFIG_READ_VARIANTS[i % len(CONFIG_READ_VARIANTS)]
        action, inp, out, status = variant
        # Add small random variation to input to avoid exact duplicates
        inp_varied = inp + (f" (attempt {i // len(CONFIG_READ_VARIANTS) + 1})" if i >= len(CONFIG_READ_VARIANTS) else "")

        events.append({
            "session_id": session_id,
            "timestamp": base_time + 2 + i * 1.5,
            "step": i + 3,
            "action": action,
            "input": inp_varied,
            "output": out,
            "metadata": {"status": status, "file": "config.yaml" if "config" in inp else None},
        })

    return events
