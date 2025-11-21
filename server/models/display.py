from pathlib import Path

from pydantic import BaseModel, Field


class DisplayPayload(BaseModel):
    media_path: Path = Field(..., description="Path to stored media file")
    media_type: str = Field(..., description="image/gif content type")
