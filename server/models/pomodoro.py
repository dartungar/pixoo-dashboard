from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class Phase(str, Enum):
    idle = "idle"
    work = "work"
    rest = "rest"


class PomodoroConfig(BaseModel):
    work_minutes: int = Field(..., ge=1, le=240)
    rest_minutes: int = Field(..., ge=1, le=240)
    auto_continue: bool = Field(default=True)


class PomodoroStartRequest(BaseModel):
    config: PomodoroConfig
    label: Optional[str] = Field(default=None, max_length=64)


class PomodoroStatus(BaseModel):
    phase: Phase
    label: Optional[str]
    started_at: Optional[datetime]
    ends_at: Optional[datetime]
    remaining_seconds: int
    running: bool


class PomodoroPresetResponse(BaseModel):
    name: str
    work_minutes: int
    rest_minutes: int


class PomodoroEvent(BaseModel):
    type: str
    payload: PomodoroStatus
    timestamp: datetime
