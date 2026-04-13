from sentence_transformers import SentenceTransformer
import numpy as np
from app.models import NormalizedEvent

_model = None


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def embed_event(event: NormalizedEvent) -> np.ndarray:
    """
    Embed an event into a vector in semantic state space.

    The embedding combines:
    - Semantic content of input + output (dominant signal)
    - Action type (structural signal)
    - Success/failure flag (outcome signal)

    These are concatenated and L2-normalized to unit sphere.
    This ensures cosine distance = geometric angle between states.
    """
    model = get_model()

    # Semantic embedding of input + output
    text = f"{event.action.value}: {event.input} -> {event.output}"
    text_vec = model.encode(text, normalize_embeddings=True)  # 384-dim

    # Action type one-hot (4 dims)
    action_map = {"read_file": 0, "write_file": 1, "run_command": 2, "llm_call": 3}
    action_vec = np.zeros(4)
    action_vec[action_map.get(event.action.value, 3)] = 1.0

    # Outcome signal (1 dim)
    outcome = np.array([1.0 if event.metadata.status.value == "success" else -1.0])

    # Combine and normalize
    combined = np.concatenate([text_vec, action_vec * 0.2, outcome * 0.1])
    norm = np.linalg.norm(combined)
    return combined / (norm + 1e-8)


def cosine_distance(a: np.ndarray, b: np.ndarray) -> float:
    """
    Cosine distance in [0, 1].
    0 = identical direction, 1 = orthogonal, 2 = opposite.
    Clipped to [0, 1] for practical use.
    """
    dot = np.dot(a, b)
    return float(np.clip(1.0 - dot, 0.0, 1.0))


def embed_trajectory(events: list) -> list:
    """Embed a list of events into a trajectory (list of vectors)."""
    return [embed_event(e) for e in events]
