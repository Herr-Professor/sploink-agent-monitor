"""
Loop Detection via Recurrence Quantification Analysis (RQA)

Physical basis: A loop in agent behavior is a limit cycle in state space.
The agent revisits regions it has already been to.

Recurrence plots reveal this: if step i and step j visit similar states,
cell (i,j) = 1. Loops appear as diagonal lines parallel to the main diagonal.

We quantify looping with Recurrence Rate (RR) — the fraction of 1s in the matrix.
High RR means the trajectory is retracing itself → looping behavior.

Threshold reasoning:
- RR < 0.15: normal (some revisiting is expected in any sequential task)
- 0.15 ≤ RR < 0.30: suspicious, flag as light looping
- RR ≥ 0.30: strong loop signal
"""

import numpy as np
from typing import List, Tuple
from app.embedder import cosine_distance

EPSILON = 0.25          # distance threshold for "close enough" in state space
LOOP_THRESHOLD = 0.25   # recurrence rate above which we declare looping
LIGHT_LOOP_THRESHOLD = 0.15


def compute_recurrence_matrix(trajectory: List[np.ndarray], epsilon: float = EPSILON) -> np.ndarray:
    """
    Compute NxN recurrence matrix.
    R[i][j] = 1 if state i and state j are within epsilon of each other.
    """
    n = len(trajectory)
    if n < 2:
        return np.zeros((1, 1))

    R = np.zeros((n, n))
    for i in range(n):
        for j in range(n):
            if i != j:  # exclude self-recurrence on diagonal
                dist = cosine_distance(trajectory[i], trajectory[j])
                R[i][j] = 1.0 if dist < epsilon else 0.0
    return R


def recurrence_rate(R: np.ndarray) -> float:
    """Fraction of recurrent points (excluding main diagonal)."""
    n = R.shape[0]
    if n < 2:
        return 0.0
    total = n * n - n  # exclude diagonal
    return float(np.sum(R) / total)


def find_loop_ranges(R: np.ndarray, min_diag_length: int = 3) -> List[Tuple[int, int]]:
    """
    Find step ranges where looping occurs.
    Diagonal lines in R matrix indicate recurring subsequences.
    Returns list of (start_step, end_step) tuples.
    """
    n = R.shape[0]
    loop_ranges = []

    # Check each diagonal offset
    for offset in range(1, n):
        diag = np.diag(R, offset)
        # Find runs of 1s
        start = None
        for k, val in enumerate(diag):
            if val == 1.0 and start is None:
                start = k
            elif val == 0.0 and start is not None:
                if k - start >= min_diag_length:
                    loop_ranges.append((start, k + offset))
                start = None
        if start is not None and len(diag) - start >= min_diag_length:
            loop_ranges.append((start, len(diag) + offset))

    return loop_ranges


def detect_loop(trajectory: List[np.ndarray]) -> dict:
    """
    Main loop detection function.
    Returns detection result with score, ranges, and human-readable description.
    """
    if len(trajectory) < 4:
        return {"detected": False, "score": 0.0, "description": "Insufficient data", "ranges": []}

    R = compute_recurrence_matrix(trajectory)
    rr = recurrence_rate(R)
    ranges = find_loop_ranges(R)

    detected = rr >= LIGHT_LOOP_THRESHOLD
    severity = min(rr / LOOP_THRESHOLD, 1.0)

    description = (
        f"Recurrence rate {rr:.2%} — agent is revisiting similar states repeatedly. "
        f"Found {len(ranges)} recurring subsequences."
        if detected else
        f"Recurrence rate {rr:.2%} — trajectory is progressing normally."
    )

    return {
        "detected": detected,
        "score": float(rr),
        "severity": float(severity),
        "description": description,
        "ranges": ranges[:5],  # top 5 loop ranges
    }
