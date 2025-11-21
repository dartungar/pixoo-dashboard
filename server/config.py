from pathlib import Path
from typing import List

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class PomodoroPreset(BaseModel):
    name: str = Field(..., min_length=1)
    work_minutes: int = Field(..., ge=1)
    rest_minutes: int = Field(..., ge=1)


BASE_DIR = Path(__file__).resolve().parent


class Settings(BaseSettings):
    """Application-level settings sourced from env vars or defaults."""

    model_config = SettingsConfigDict(env_prefix="PIXOO_", env_file=".env", env_nested_delimiter="__")

    device_ip: str | None = Field(default=None, description="Pixoo device IP")
    media_root: Path = Field(default=BASE_DIR.parent / "media" / "uploads", description="Directory for uploaded assets")
    data_root: Path = Field(default=BASE_DIR.parent / "data", description="Directory for persisted data")
    media_base_url: str | None = Field(
        default=None,
        description="Publicly reachable base URL pointing at the media directory (e.g. http://192.168.1.10:8000/media/uploads)",
    )
    presets: List[PomodoroPreset] = Field(
        default_factory=lambda: [
            PomodoroPreset(name="Pomodoro", work_minutes=25, rest_minutes=5),
            PomodoroPreset(name="LongFocus", work_minutes=50, rest_minutes=15),
        ]
    )
    sse_heartbeat_interval: int = Field(default=15, ge=5, description="Seconds between SSE heartbeats")


settings = Settings()

settings.media_root.mkdir(parents=True, exist_ok=True)
settings.data_root.mkdir(parents=True, exist_ok=True)
