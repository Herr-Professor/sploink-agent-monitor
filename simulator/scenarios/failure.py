import time
import random

INITIAL_STEPS = [
    ("llm_call", "Plan database schema migration from v1 to v2", "Migration plan: add 3 tables, modify 2 columns", "success"),
    ("run_command", "Create migration file: alembic revision --autogenerate", "Generated migration: 20240115_add_user_preferences", "success"),
    ("run_command", "Apply migration: alembic upgrade head", "Running migration...", "success"),
]

FAILING_ATTEMPTS = [
    ("run_command", "Verify migration: alembic current", "ERROR: relation 'user_preferences' does not exist", "failure"),
    ("llm_call", "Diagnose migration failure: check alembic history", "Possible issue: migration not fully applied", "failure"),
    ("run_command", "Retry migration: alembic upgrade head --sql", "ERROR: column 'preferences_json' already exists", "failure"),
    ("run_command", "Rollback: alembic downgrade -1", "ERROR: Cannot downgrade past base revision", "failure"),
    ("llm_call", "Attempt manual migration fix via SQL", "Generated fix SQL but cannot verify without DB access", "failure"),
    ("run_command", "Apply SQL fix: psql -f fix_migration.sql", "ERROR: syntax error at or near 'COLUMN'", "failure"),
    ("run_command", "Check DB state: psql -c '\\d user_preferences'", "ERROR: connection to server failed: FATAL auth failed", "failure"),
    ("llm_call", "Re-attempt connection with different credentials", "Generated new connection string but credentials unknown", "failure"),
    ("run_command", "Try pg_restore from backup", "ERROR: pg_restore: [archiver] input file does not appear to be a valid archive", "failure"),
    ("run_command", "Retry migration with verbose flag", "ERROR: alembic.util.exc.CommandError: Can't locate revision", "failure"),
]


def generate_failure(session_id: str, num_steps: int = 18) -> list:
    events = []
    base_time = time.time()

    for i, (action, inp, out, status) in enumerate(INITIAL_STEPS):
        events.append({
            "session_id": session_id,
            "timestamp": base_time + i * 1.5,
            "step": i + 1,
            "action": action,
            "input": inp,
            "output": out,
            "metadata": {"status": status},
        })

    num_failures = num_steps - len(INITIAL_STEPS)
    for i in range(num_failures):
        step_data = FAILING_ATTEMPTS[i % len(FAILING_ATTEMPTS)]
        action, inp, out, status = step_data
        step_num = len(INITIAL_STEPS) + i + 1
        inp_varied = inp + (f" [retry {i // len(FAILING_ATTEMPTS) + 1}]" if i >= len(FAILING_ATTEMPTS) else "")

        events.append({
            "session_id": session_id,
            "timestamp": base_time + len(INITIAL_STEPS) * 1.5 + i * 2.0,
            "step": step_num,
            "action": action,
            "input": inp_varied,
            "output": out,
            "metadata": {"status": status},
        })

    return events
