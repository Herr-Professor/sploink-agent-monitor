"""
Drift Detection via Centroid Displacement Analysis

Physical basis: Drift is a bifurcation — the agent's attractor shifts mid-session.
The agent was pursuing one goal, then suddenly shifts to another.

We track the centroid (center of mass) of rolling windows of the trajectory.
A sudden large displacement between consecutive centroids = bifurcation = drift.

This is equivalent to tracking the movement of a dynamical system's attractor
through phase space. A stable agent has a slowly moving centroid. A drifting
agent has a sudden jump.

Threshold reasoning:
- Centroid displacement < 0.20: stable behavior (gradual topic progression is normal)
- 0.20 ≤ displacement < 0.40: notable shift, flag as light drift
- displacement ≥ 0.40: strong drift signal (hard topic change)

Window size = 5: captures local context without being too sensitive to single events.
Too small (2-3): too noisy. Too large (10+): misses sharp transitions.
"""

import numpy as np
from typing import List, Tuple, Optional
from app.embedder import cosine_distance

WINDOW_SIZE = 5
DRIFT_THRESHOLD = 0.35
LIGHT_DRIFT_THRESHOLD = 0.20


def compute_centroids(trajectory: List[np.ndarray], window: int = WINDOW_SIZE) -> List[np.ndarray]:
    """Compute rolling window centroids of the trajectory."""
    centroids = []
    for i in range(len(trajectory) - window + 1):
        window_vecs = trajectory[i:i + window]
        centroid = np.mean(window_vecs, axis=0)
        norm = np.linalg.norm(centroid)
        centroids.append(centroid / (norm + 1e-8))
    return centroids


def compute_displacements(centroids: List[np.ndarray]) -> List[float]:
    """Compute cosine distance between consecutive centroids."""
    displacements = []
    for i in range(1, len(centroids)):
        d = cosine_distance(centroids[i], centroids[i - 1])
        displacements.append(d)
    return displacements


def detect_drift(trajectory: List[np.ndarray]) -> dict:
    """
    Main drift detection function.
    Returns detection result with score, bifurcation point, and description.
    """
    if len(trajectory) < WINDOW_SIZE + 2:
        return {
            "detected": False,
            "score": 0.0,
            "description": "Insufficient data for drift detection",
            "bifurcation_step": None,
        }

    centroids = compute_centroids(trajectory)
    displacements = compute_displacements(centroids)

    if not displacements:
        return {"detected": False, "score": 0.0, "description": "No displacement data", "bifurcation_step": None}

    max_displacement = float(np.max(displacements))
    bifurcation_idx = int(np.argmax(displacements))
    bifurcation_step = bifurcation_idx + WINDOW_SIZE  # map back to original step index

    detected = max_displacement >= LIGHT_DRIFT_THRESHOLD
    severity = min(max_displacement / DRIFT_THRESHOLD, 1.0)

    # Compute phase separation: difference in centroid direction before and after bifurcation
    pre_centroid = centroids[bifurcation_idx]
    post_centroid = centroids[min(bifurcation_idx + 1, len(centroids) - 1)]
    phase_separation = cosine_distance(pre_centroid, post_centroid)

    description = (
        f"Centroid displacement of {max_displacement:.3f} detected at step ~{bifurcation_step}. "
        f"Phase separation between pre/post drift: {phase_separation:.3f}. "
        f"Agent appears to have changed direction or intent."
        if detected else
        f"Max centroid displacement {max_displacement:.3f} — trajectory is semantically stable."
    )

    return {
        "detected": detected,
        "score": float(max_displacement),
        "severity": float(severity),
        "description": description,
        "bifurcation_step": bifurcation_step if detected else None,
        "displacements": displacements,
    }
