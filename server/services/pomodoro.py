from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from typing import AsyncGenerator, Dict, Optional, Set

from ..config import settings
from ..models.pomodoro import Phase, PomodoroEvent, PomodoroStartRequest, PomodoroStatus
from ..services.pixoo_client import PixooController
from ..storage.local_store import LocalStore


class PomodoroManager:
    """Coordinates timer state, Pixoo updates, and SSE broadcasts."""

    def __init__(self, pixoo: PixooController, store: LocalStore) -> None:
        self._pixoo = pixoo
        self._store = store
        self._state = PomodoroStatus(
            phase=Phase.idle,
            label=None,
            started_at=None,
            ends_at=None,
            remaining_seconds=0,
            running=False,
        )
        self._listeners: Set[asyncio.Queue[PomodoroEvent]] = set()
        self._task: Optional[asyncio.Task[None]] = None
        self._stop_event = asyncio.Event()
        self._lock = asyncio.Lock()

    async def start(self, request: PomodoroStartRequest) -> PomodoroStatus:
        async with self._lock:
            await self._stop_locked(clear_display=False)
            self._store.set_last_config(request.model_dump())
            self._stop_event = asyncio.Event()
            self._state = self._state.model_copy(
                update={
                    "phase": Phase.work,
                    "label": request.label or "Focus",
                    "started_at": datetime.now(UTC),
                    "ends_at": None,
                    "remaining_seconds": request.config.work_minutes * 60,
                    "running": True,
                }
            )
            self._broadcast("started")
            self._task = asyncio.create_task(self._run_cycle(request))
            return self._state

    async def stop(self) -> PomodoroStatus:
        async with self._lock:
            await self._stop_locked()
            return self._state

    async def _stop_locked(self, clear_display: bool = True) -> None:
        self._stop_event.set()
        if self._task and not self._task.done():
            await self._task
        self._task = None
        self._stop_event = asyncio.Event()
        self._state = PomodoroStatus(
            phase=Phase.idle,
            label=None,
            started_at=None,
            ends_at=None,
            remaining_seconds=0,
            running=False,
        )
        if clear_display:
            try:
                await self._pixoo.clear()
            except Exception:
                pass
        self._broadcast("stopped")

    async def _run_cycle(self, request: PomodoroStartRequest) -> None:
        config = request.config
        label = request.label or "Focus"
        try:
            while not self._stop_event.is_set():
                await self._pixoo.play_chime("work")
                await self._run_phase(Phase.work, config.work_minutes * 60, label)
                if self._stop_event.is_set():
                    break
                await self._pixoo.play_chime("rest")
                await self._run_phase(Phase.rest, config.rest_minutes * 60, "Rest")
                if not config.auto_continue:
                    break
        finally:
            await self._complete_cycle()

    async def _run_phase(self, phase: Phase, duration_seconds: int, label: str) -> None:
        if duration_seconds <= 0:
            return
        start_time = datetime.now(UTC)
        end_time = start_time + timedelta(seconds=duration_seconds)
        self._state = self._state.model_copy(
            update={
                "phase": phase,
                "label": label,
                "started_at": start_time,
                "ends_at": end_time,
                "remaining_seconds": duration_seconds,
                "running": True,
            }
        )
        self._broadcast("phase")
        remaining = duration_seconds
        total_seconds = max(1, duration_seconds)
        while remaining >= 0 and not self._stop_event.is_set():
            try:
                await self._pixoo.render_pomodoro(label, remaining, total_seconds, phase)
            except Exception:
                pass
            self._state = self._state.model_copy(update={"remaining_seconds": max(0, remaining)})
            self._broadcast("tick")
            await asyncio.sleep(1)
            remaining = int((end_time - datetime.now(UTC)).total_seconds())

    async def _complete_cycle(self) -> None:
        if self._state.phase != Phase.idle:
            self._state = self._state.model_copy(
                update={
                    "running": False,
                    "remaining_seconds": 0,
                    "phase": Phase.idle,
                    "label": None,
                    "started_at": None,
                    "ends_at": None,
                }
            )
            self._broadcast("completed")
            try:
                await self._pixoo.play_chime("done")
            except Exception:
                pass
        try:
            await self._pixoo.clear()
        except Exception:
            pass

    def status(self) -> PomodoroStatus:
        return self._state

    async def subscribe(self) -> AsyncGenerator[str, None]:
        queue: asyncio.Queue[PomodoroEvent] = asyncio.Queue()
        self._listeners.add(queue)
        queue.put_nowait(PomodoroEvent(type="snapshot", payload=self._state, timestamp=datetime.now(UTC)))
        heartbeat = asyncio.create_task(self._heartbeat(queue))
        try:
            while True:
                event = await queue.get()
                yield f"event: {event.type}\ndata: {event.payload.model_dump_json()}\n\n"
        finally:
            heartbeat.cancel()
            self._listeners.discard(queue)

    async def _heartbeat(self, queue: asyncio.Queue[PomodoroEvent]) -> None:
        while True:
            await asyncio.sleep(settings.sse_heartbeat_interval)
            queue.put_nowait(PomodoroEvent(type="heartbeat", payload=self._state, timestamp=datetime.now(UTC)))

    def _broadcast(self, event_type: str) -> None:
        event = PomodoroEvent(type=event_type, payload=self._state, timestamp=datetime.now(UTC))
        for queue in list(self._listeners):
            try:
                queue.put_nowait(event)
            except asyncio.QueueFull:
                continue

    def last_config(self) -> Optional[Dict[str, object]]:
        return self._store.get_last_config()
