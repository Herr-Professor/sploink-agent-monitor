"""
Session Health Scorer

Combines loop, drift, and failure signals into a single session status.
Priority order: failing > looping > drifting > healthy

Severity weighting:
- A session can show multiple issues simultaneously (e.g., drifting AND failing)
- The primary status is the highest-severity single signal
- All issues are reported in the detail view
"""

from typing import List
from app.models import SessionStatus, DetectedIssue, SessionSummary, NormalizedEvent, ActionType
from app.detection.loop import detect_loop
from app.detection.drift import detect_drift
from app.detection.failure import detect_failure
from app.embedder import embed_trajectory
import time


def build_session_summary(session_id: str, events: List[NormalizedEvent]) -> dict:
    """
    Full session analysis. Returns all metrics and status.
    """
    if not events:
        return {
            "session_id": session_id,
            "status": SessionStatus.healthy,
            "total_steps": 0,
            "success_count": 0,
            "failure_count": 0,
            "success_ratio": 1.0,
            "action_distribution": {},
            "issues": [],
            "recurrence_rate": 0.0,
            "drift_score": 0.0,
            "divergence_score": 0.0,
            "insights": "No events yet.",
            "last_updated": time.time(),
        }

    # Basic metrics
    total = len(events)
    success_count = sum(1 for e in events if e.metadata.status.value == "success")
    failure_count = total - success_count
    success_ratio = success_count / total if total > 0 else 1.0

    action_dist = {}
    for e in events:
        action_dist[e.action.value] = action_dist.get(e.action.value, 0) + 1

    # Embed trajectory
    trajectory = embed_trajectory(events)

    # Run detectors
    loop_result = detect_loop(trajectory)
    drift_result = detect_drift(trajectory)
    failure_result = detect_failure(trajectory, events)

    # Build issue list
    issues: List[DetectedIssue] = []

    if loop_result["detected"]:
        ranges = [list(r) for r in loop_result.get("ranges", [])]
        issues.append(DetectedIssue(
            type="loop",
            severity=loop_result["severity"],
            description=loop_result["description"],
            step_range=ranges[0] if ranges else None,
        ))

    if drift_result["detected"]:
        bp = drift_result.get("bifurcation_step")
        issues.append(DetectedIssue(
            type="drift",
            severity=drift_result["severity"],
            description=drift_result["description"],
            step_range=[bp, total] if bp is not None else None,
        ))

    if failure_result["detected"]:
        issues.append(DetectedIssue(
            type="failure",
            severity=failure_result["severity"],
            description=failure_result["description"],
        ))

    # Determine primary status
    if failure_result["detected"] and failure_result["severity"] > 0.4:
        status = SessionStatus.failing
    elif loop_result["detected"] and loop_result["severity"] > 0.4:
        status = SessionStatus.looping
    elif drift_result["detected"] and drift_result["severity"] > 0.4:
        status = SessionStatus.drifting
    elif any(i.severity > 0.2 for i in issues):
        # Secondary-severity issues pick the most prominent
        if issues:
            top = max(issues, key=lambda i: i.severity)
            status = SessionStatus(top.type) if top.type in ("loop", "drift", "failure") else SessionStatus.healthy
        else:
            status = SessionStatus.healthy
    else:
        status = SessionStatus.healthy

    # Generate natural language insight
    insights = _generate_insight(status, issues, total, success_ratio, action_dist)

    return {
        "session_id": session_id,
        "status": status,
        "total_steps": total,
        "success_count": success_count,
        "failure_count": failure_count,
        "success_ratio": success_ratio,
        "action_distribution": action_dist,
        "issues": issues,
        "recurrence_rate": loop_result["score"],
        "drift_score": drift_result["score"],
        "divergence_score": failure_result.get("lyapunov_rate", 0.0),
        "insights": insights,
        "last_updated": time.time(),
    }


def _generate_insight(status, issues, total, success_ratio, action_dist) -> str:
    if status == SessionStatus.healthy:
        dominant = max(action_dist, key=action_dist.get) if action_dist else "unknown"
        return (
            f"Session is progressing normally across {total} steps "
            f"with {success_ratio:.0%} success rate. "
            f"Primary activity: {dominant}."
        )
    parts = [f"Session flagged as {status.value}."]
    for issue in issues:
        parts.append(issue.description)
    return " ".join(parts)
