import time
import random

NORMAL_STEPS = [
    ("read_file", "Read project requirements from spec.md", "Found 12 requirements, 3 high priority", "success"),
    ("llm_call", "Analyze requirements and plan implementation", "Generated implementation plan with 5 modules", "success"),
    ("write_file", "Create project scaffold in src/", "Created src/__init__.py and src/main.py", "success"),
    ("llm_call", "Generate module interfaces based on plan", "Defined 5 interfaces with type signatures", "success"),
    ("write_file", "Implement data models in src/models.py", "Written 3 Pydantic models", "success"),
    ("run_command", "Run type checker: mypy src/", "No errors found", "success"),
    ("llm_call", "Implement core business logic in src/core.py", "Core functions implemented", "success"),
    ("write_file", "Write unit tests in tests/test_core.py", "12 test cases written", "success"),
    ("run_command", "Run tests: pytest tests/", "12 passed, 0 failed", "success"),
    ("llm_call", "Review code for edge cases", "Found 2 edge cases, implementing fixes", "success"),
    ("write_file", "Apply edge case fixes to src/core.py", "Fixes applied successfully", "success"),
    ("run_command", "Run full test suite with coverage", "Coverage: 94%, all tests passing", "success"),
    ("write_file", "Update README with setup instructions", "README updated", "success"),
    ("run_command", "Run linter: ruff check src/", "No linting errors", "success"),
    ("llm_call", "Final review of all changes", "Code is ready for review", "success"),
]


def generate_normal(session_id: str, num_steps: int = 15) -> list:
    events = []
    base_time = time.time()
    for i, (action, inp, out, status) in enumerate(NORMAL_STEPS[:num_steps]):
        events.append({
            "session_id": session_id,
            "timestamp": base_time + i * 2.0,
            "step": i + 1,
            "action": action,
            "input": inp,
            "output": out,
            "metadata": {"status": status, "file": inp.split()[-1] if "." in inp else None},
        })
    return events
