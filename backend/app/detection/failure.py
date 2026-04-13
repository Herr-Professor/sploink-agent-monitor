"""
Failure Detection — Lyapunov-Inspired Divergence + Consecutive Failures

Two complementary signals:

1. CONSECUTIVE FAILURE COUNTER (local signal)
   Simple but robust. 3+ consecutive failures is abnormal in any agent.

2. LYAPUNOV DIVERGENCE SCORE (global signal)
   Physical basis: A failing system shows exponential divergence from the
   "success manifold" — the region of state space that successful operations
   occupy. We fit an exponential to the distance-from-success trajectory.
   A positive growth rate (Lyapunov exponent > 0) = unstable, diverging = failing.

   This catches slow degradation that the consecutive counter misses:
   scattered failures that don't happen consecutively but indicate a
   system trending toward collapse.

Threshold reasoning:
- Consecutive failures ≥ 3: clear failure pattern
- Failure ratio > 0.5: more than half of steps are failing
- Lyapunov growth rate > 0.05: trajectory is diverging from success manifold
"""

import numpy as np
from typing import List
from app.models import NormalizedEvent, EventStatus
from app.embedder import cosine_distance, embed_event

CONSECUTIVE_FAIL_THRESHOLD = 3
FAILURE_RATIO_THRESHOLD = 0.40
LYAPUNOV_THRESHOLD = 0.05

# Reference centroid for "success" — computed lazily from successful events
_success_anchor: np.ndarray = None


def get_success_anchor(trajectory: List[np.ndarray], events: List[NormalizedEvent]) -> np.ndarray:
    """
    Compute the centroid of all successful event vectors.
    Falls back to the mean of early-session vectors if no successes yet.
    """
    success_vecs = [
        trajectory[i] for i, e in enumerate(events)
        if i < len(trajectory) and e.metadata.status == EventStatus.success
    ]
    if len(success_vecs) >= 2:
        anchor = np.mean(success_vecs, axis=0)
        return anchor / (np.linalg.norm(anchor) + 1e-8)
    elif len(trajectory) >= 2:
        # Use first third of trajectory as proxy for initial goal
        n = max(2, len(trajectory) // 3)
        anchor = np.mean(trajectory[:n], axis=0)
        return anchor / (np.linalg.norm(anchor) + 1e-8)
    else:
        return trajectory[0]


def compute_lyapunov_score(trajectory: List[np.ndarray], events: List[NormalizedEvent]) -> float:
    """
    Fit an exponential to the distance-from-success trajectory.
    Returns the growth rate (positive = diverging = failing).
    """
    if len(trajectory) < 4:
        return 0.0

    anchor = get_success_anchor(trajectory, events)
    distances = [cosine_distance(v, anchor) for v in trajectory]

    # Fit log(distances) ~ growth_rate * step (linear regression on log scale)
    log_distances = np.log(np.array(distances) + 1e-8)
    steps = np.arange(len(log_distances))

    try:
        coeffs = np.polyfit(steps, log_distances, 1)
        growth_rate = float(coeffs[0])
    except Exception:
        growth_rate = 0.0

    return growth_rate


def count_consecutive_failures(events: List[NormalizedEvent]) -> int:
    """Count the current run of consecutive failures from the most recent events."""
    count = 0
    for event in reversed(events):
        if event.metadata.status == EventStatus.failure:
            count += 1
        else:
            break
    return count


def compute_failure_ratio(events: List[NormalizedEvent]) -> float:
    if not events:
        return 0.0
    failures = sum(1 for e in events if e.metadata.status == EventStatus.failure)
    return failures / len(events)


def detect_failure(trajectory: List[np.ndarray], events: List[NormalizedEvent]) -> dict:
    """
    Main failure detection function.
    """
    if len(events) < 2:
        return {"detected": False, "score": 0.0, "description": "Insufficient data", "severity": 0.0}

    consecutive = count_consecutive_failures(events)
    ratio = compute_failure_ratio(events)
    lyapunov = compute_lyapunov_score(trajectory, events) if len(trajectory) >= 4 else 0.0

    # Combine signals with weighted score
    consecutive_signal = min(consecutive / CONSECUTIVE_FAIL_THRESHOLD, 1.0)
    ratio_signal = min(ratio / FAILURE_RATIO_THRESHOLD, 1.0)
    lyapunov_signal = max(0.0, min(lyapunov / LYAPUNOV_THRESHOLD, 1.0))

    combined_score = (
        0.4 * consecutive_signal +
        0.35 * ratio_signal +
        0.25 * lyapunov_signal
    )

    detected = (
        consecutive >= CONSECUTIVE_FAIL_THRESHOLD or
        ratio >= FAILURE_RATIO_THRESHOLD or
        lyapunov >= LYAPUNOV_THRESHOLD
    )

    description = (
        f"{consecutive} consecutive failures, {ratio:.0%} overall failure rate. "
        f"Lyapunov growth rate: {lyapunov:.4f} "
        f"({'diverging from success manifold' if lyapunov > LYAPUNOV_THRESHOLD else 'stable'})."
        if detected else
        f"Failure rate {ratio:.0%} within normal bounds. System is stable."
    )

    return {
        "detected": detected,
        "score": float(combined_score),
        "severity": float(combined_score),
        "description": description,
        "consecutive_failures": consecutive,
        "failure_ratio": float(ratio),
        "lyapunov_rate": float(lyapunov),
    }
