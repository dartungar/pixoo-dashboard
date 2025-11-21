from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from pydantic import BaseModel

from ..config import settings
from ..dependencies import get_pixoo_controller
from ..utils.media import normalize_media, save_upload

router = APIRouter(prefix="/display", tags=["display"])

ALLOWED_TYPES = {"image/gif", "image/png", "image/jpeg", "image/webp"}


class DisplayRequest(BaseModel):
    filename: str


def _media_listing() -> list[dict]:
    entries: list[dict] = []
    for file in sorted(settings.media_root.glob("*")):
        if file.is_file():
            entries.append({"name": file.name, "size": file.stat().st_size})
    return entries


@router.get("/")
def list_media():
    return {"items": _media_listing()}


@router.post("/upload")
async def upload_media(file: UploadFile, controller=Depends(get_pixoo_controller)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported file type")
    target = await save_upload(file, settings.media_root)
    try:
        await controller.display_image(target)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    return {"filename": target.name}


@router.post("/show")
async def show_existing(payload: DisplayRequest, controller=Depends(get_pixoo_controller)):
    target = settings.media_root / Path(payload.filename).name
    if not target.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")
    if target.suffix.lower() != ".gif":
        target = await normalize_media(target)
    try:
        await controller.display_image(target)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc
    return {"filename": target.name}
