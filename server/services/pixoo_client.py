from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Optional, Sequence

from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageSequence
from pixoo import Pixoo  # type: ignore

from ..config import settings
from ..models.pomodoro import Phase

logger = logging.getLogger(__name__)


class PixooController:
    """Thin wrapper that centralizes Pixoo operations with basic retries."""

    def __init__(self, device_ip: Optional[str] = None) -> None:
        self._device_ip = device_ip
        self._client: Optional[Pixoo] = None
        self._animation_task: Optional[asyncio.Task[None]] = None
        self._animation_stop: Optional[asyncio.Event] = None
        if device_ip:
            self._connect(device_ip)
        try:
            self._font_large = ImageFont.truetype("DejaVuSans.ttf", 16)
            self._font_small = ImageFont.truetype("DejaVuSans.ttf", 11)
        except Exception:
            default_font = ImageFont.load_default()
            self._font_large = default_font
            self._font_small = default_font

        self._melodies: dict[str, list[tuple[int, int, int, int]]] = {
            "work": [
                (180, 40, 260, 60),
                (220, 40, 280, 80),
                (260, 50, 300, 120),
            ],
            "rest": [
                (140, 40, 220, 40),
                (140, 40, 220, 40),
                (220, 60, 320, 120),
            ],
            "done": [(400, 80, 520, 150), (200, 80, 420, 0)],
        }

    def _connect(self, ip: str) -> None:
        logger.info("Connecting to Pixoo at %s", ip)
        self._client = Pixoo(ip, refresh_connection_automatically=True)
        self._device_ip = ip

    def configure(self, ip: str) -> None:
        if ip == self._device_ip and self._client:
            return
        self._connect(ip)

    def ensure_client(self) -> Pixoo:
        if not self._client or not self._device_ip:
            raise RuntimeError("Pixoo device IP is not configured yet")
        return self._client

    async def display_image(self, image_path: Path) -> None:
        client = self.ensure_client()
        logger.info("Displaying media %s", image_path)
        loop = asyncio.get_running_loop()
        await self._stop_animation()
        if image_path.suffix.lower() == ".gif":
            if await self._stream_gif(client, image_path):
                return
            await self._play_inline_gif(client, image_path)
            return
        draw_image = getattr(client, "draw_image", None)
        if draw_image:
            await loop.run_in_executor(None, draw_image, str(image_path))
            push_method = getattr(client, "push", None)
            if push_method:
                await loop.run_in_executor(None, push_method)
            return
        play_method = getattr(client, "play_local_gif", None)
        if play_method:
            await loop.run_in_executor(None, play_method, str(image_path))
        else:
            logger.warning("pixoo library is missing draw_image/play_local_gif methods")

    async def show_timer(self, label: str, minutes: int, seconds: int) -> None:
        client = self.ensure_client()
        text = f"{label[:6]} {minutes:02d}:{seconds:02d}".strip()
        loop = asyncio.get_running_loop()

        async def _draw_via(method, *args):
            await loop.run_in_executor(None, method, *args)

        clear_method = getattr(client, "clear", None)
        if clear_method:
            await loop.run_in_executor(None, clear_method)

        draw_method = getattr(client, "draw_text", None)
        if draw_method:
            await _draw_via(draw_method, text, (0, 0), (255, 255, 255))
        else:
            alt_method = getattr(client, "draw_text_at_location_rgb", None)
            if alt_method:
                await _draw_via(alt_method, text, 0, 0, 255, 255, 255)
            else:
                logger.warning("pixoo library version is missing text drawing helpers")
                return

        push_method = getattr(client, "push", None)
        if push_method:
            await loop.run_in_executor(None, push_method)

    async def render_pomodoro(self, label: str, remaining: int, total: int, phase: Phase) -> None:
        client = self.ensure_client()
        loop = asyncio.get_running_loop()
        await self._stop_animation()
        draw_image = getattr(client, "draw_image", None)
        if not draw_image:
            minutes, seconds = divmod(max(0, remaining), 60)
            await self.show_timer(label, minutes, seconds)
            return

        frame = self._build_donut_frame(label, remaining, total, phase)
        await loop.run_in_executor(None, draw_image, frame)
        push_method = getattr(client, "push", None)
        if push_method:
            await loop.run_in_executor(None, push_method)

    def _build_donut_frame(self, label: str, remaining: int, total: int, phase: Phase) -> Image.Image:
        size = 64
        image = Image.new("RGB", (size, size), (0, 0, 0))
        draw = ImageDraw.Draw(image)
        outer = (6, 6, size - 6, size - 6)
        draw.arc(outer, start=0, end=360, fill=(50, 50, 50), width=5)
        progress = 0.0 if total <= 0 else max(0.0, min(1.0, 1 - (remaining / total)))
        sweep = max(2, int(progress * 360))
        color = (220, 84, 84) if phase == Phase.work else (94, 202, 134)
        draw.arc(outer, start=-90, end=-90 + sweep, fill=color, width=7)
        minutes, seconds = divmod(max(0, remaining), 60)
        time_text = f"{minutes:02d}:{seconds:02d}"
        label_text = label[:8]
        self._center_text(draw, time_text, size / 2, size / 2 - 4, self._font_large)
        self._center_text(draw, label_text, size / 2, size - 10, self._font_small, fill=(180, 180, 180))
        return image

    def _center_text(
        self,
        draw: ImageDraw.ImageDraw,
        text: str,
        cx: float,
        cy: float,
        font: ImageFont.ImageFont,
        fill: tuple[int, int, int] = (255, 255, 255),
    ) -> None:
        bbox = draw.textbbox((0, 0), text, font=font)
        width = bbox[2] - bbox[0]
        height = bbox[3] - bbox[1]
        draw.text((cx - width / 2, cy - height / 2), text, font=font, fill=fill)

    def _media_url(self, path: Path) -> Optional[str]:
        base = settings.media_base_url
        if not base:
            logger.debug("media_base_url not configured; animated GIF playback disabled")
            return None
        return f"{base.rstrip('/')}/{path.name}"

    async def clear(self) -> None:
        client = self.ensure_client()
        loop = asyncio.get_running_loop()
        await self._stop_animation()
        clear_method = getattr(client, "clear", None)
        push_method = getattr(client, "push", None)
        if clear_method:
            await loop.run_in_executor(None, clear_method)
        if push_method:
            await loop.run_in_executor(None, push_method)

    async def play_chime(self, style: str = "work") -> None:
        client = self.ensure_client()
        loop = asyncio.get_running_loop()
        buzzer = getattr(client, "sound_buzzer", None)
        if not buzzer:
            logger.warning("pixoo library version is missing sound_buzzer")
            return
        pattern = self._melodies.get(style, self._melodies["work"])
        for active_ms, inactive_ms, total_ms, pause_ms in pattern:
            await loop.run_in_executor(None, buzzer, active_ms, inactive_ms, total_ms)
            await asyncio.sleep(max(total_ms + pause_ms, 0) / 1000)

    async def _stream_gif(self, client: Pixoo, path: Path) -> bool:
        gif_url = self._media_url(path)
        play_network = getattr(client, "play_net_gif", None)
        if gif_url and play_network:
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(None, play_network, gif_url)
            return True
        return False

    async def _play_inline_gif(self, client: Pixoo, path: Path) -> None:
        loop = asyncio.get_running_loop()
        frames, delays = await loop.run_in_executor(None, self._load_gif_frames, path)
        draw_image = getattr(client, "draw_image", None)
        push_method = getattr(client, "push", None)
        if not draw_image:
            logger.warning("pixoo library missing draw_image; cannot animate GIF, showing first frame only")
            return
        if not frames:
            logger.warning("GIF %s has no frames; falling back to first frame only", path)
            await loop.run_in_executor(None, draw_image, str(path))
            if push_method:
                await loop.run_in_executor(None, push_method)
            return
        await self._start_animation(client, frames, delays)

    def _load_gif_frames(self, path: Path) -> tuple[list[Image.Image], list[int]]:
        frames: list[Image.Image] = []
        delays: list[int] = []
        with Image.open(path) as gif:
            for frame in ImageSequence.Iterator(gif):
                canvas = frame.convert("RGB")
                canvas = ImageOps.fit(canvas, (64, 64), method=Image.Resampling.NEAREST)
                frames.append(canvas.copy())
                delays.append(max(30, int(frame.info.get("duration", 120))))
        return frames, delays

    async def _start_animation(self, client: Pixoo, frames: Sequence[Image.Image], delays: Sequence[int]) -> None:
        await self._stop_animation()
        cancel = asyncio.Event()
        self._animation_stop = cancel
        self._animation_task = asyncio.create_task(self._animate_frames(client, frames, delays, cancel))

    async def _stop_animation(self) -> None:
        if self._animation_stop and not self._animation_stop.is_set():
            self._animation_stop.set()
        if self._animation_task:
            try:
                await self._animation_task
            except asyncio.CancelledError:
                pass
        self._animation_task = None
        self._animation_stop = None

    async def _animate_frames(
        self,
        client: Pixoo,
        frames: Sequence[Image.Image],
        delays: Sequence[int],
        stop_event: asyncio.Event,
    ) -> None:
        loop = asyncio.get_running_loop()
        draw_image = getattr(client, "draw_image", None)
        push_method = getattr(client, "push", None)
        if not draw_image:
            return
        while not stop_event.is_set():
            for frame, delay in zip(frames, delays):
                if stop_event.is_set():
                    break
                await loop.run_in_executor(None, draw_image, frame.copy())
                if push_method:
                    await loop.run_in_executor(None, push_method)
                await asyncio.sleep(max(delay, 30) / 1000)
