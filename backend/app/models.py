from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional, List
from enum import Enum
import time


class ActionType(str, Enum):
    read_file = "read_file"
    write_file = "write_file"
    run_command = "run_command"
    llm_call = "llm_call"


class EventStatus(str, Enum):
    success = "success"
    failure = "failure"


class EventMetadata(BaseModel):
    file: Optional[str] = None
    status: Optional[EventStatus] = EventStatus.success

    @field_validator("status", mode="before")
    @classmethod
    def default_status(cls, v):
        if v is None:
            return EventStatus.success
        return v


class IncomingEvent(BaseModel):
    session_id: str = Field(..., min_length=1)
    timestamp: Optional[float] = None
    step: Optional[int] = None
    action: Optional[ActionType] = None
    input: Optional[str] = ""
    output: Optional[str] = ""
    metadata: Optional[EventMetadata] = None

    @field_validator("timestamp", mode="before")
    @classmethod
    def default_timestamp(cls, v):
        return v if v is not None else time.time()

    @field_validator("step", mode="before")
    @classmethod
    def default_step(cls, v):
        return v if v is not None else 0

    @field_validator("action", mode="before")
    @classmethod
    def default_action(cls, v):
        return v if v is not None else ActionType.llm_call

    @field_validator("metadata", mode="before")
    @classmethod
    def default_metadata(cls, v):
        return v if v is not None else EventMetadata()


class NormalizedEvent(BaseModel):
    session_id: str
    timestamp: float
    step: int
    action: ActionType
    input: str
    output: str
    metadata: EventMetadata
    event_hash: str  # for deduplication


class SessionStatus(str, Enum):
    healthy = "healthy"
    looping = "looping"
    drifting = "drifting"
    failing = "failing"


class DetectedIssue(BaseModel):
    type: str
    severity: float  # 0.0 - 1.0
    description: str
    step_range: Optional[List[int]] = None


class SessionSummary(BaseModel):
    session_id: str
    status: SessionStatus
    total_steps: int
    success_count: int
    failure_count: int
    success_ratio: float
    action_distribution: dict
    issues: List[DetectedIssue]
    last_updated: float


class SessionDetail(SessionSummary):
    events: List[NormalizedEvent]
    recurrence_rate: float
    drift_score: float
    divergence_score: float
    insights: str
