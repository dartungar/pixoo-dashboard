from fastapi import APIRouter, Depends
from starlette.responses import StreamingResponse

from ..config import settings
from ..dependencies import get_pomodoro_manager
from ..models.pomodoro import PomodoroPresetResponse, PomodoroStartRequest

router = APIRouter(prefix="/pomodoro", tags=["pomodoro"])


@router.get("/presets", response_model=list[PomodoroPresetResponse])
def list_presets():
    return [PomodoroPresetResponse(**preset.model_dump()) for preset in settings.presets]


@router.get("/status")
def get_status(manager=Depends(get_pomodoro_manager)):
    return manager.status()


@router.post("/start")
async def start_timer(payload: PomodoroStartRequest, manager=Depends(get_pomodoro_manager)):
    return await manager.start(payload)


@router.post("/stop")
async def stop_timer(manager=Depends(get_pomodoro_manager)):
    return await manager.stop()


@router.get("/stream")
async def stream(manager=Depends(get_pomodoro_manager)):
    generator = manager.subscribe()
    return StreamingResponse(generator, media_type="text/event-stream")
