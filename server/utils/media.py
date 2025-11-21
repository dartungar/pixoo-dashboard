from __future__ import annotations

import asyncio
import secrets
from pathlib import Path

import aiofiles
from fastapi import UploadFile
from PIL import Image, ImageSequence


async def save_upload(upload: UploadFile, dest_dir: Path) -> Path:
    dest_dir.mkdir(parents=True, exist_ok=True)
    suffix = Path(upload.filename or "pixoo").suffix or ".bin"
    target = dest_dir / f"{secrets.token_hex(8)}{suffix}"
    async with aiofiles.open(target, "wb") as output:
        while chunk := await upload.read(1024 * 1024):
            await output.write(chunk)
    await upload.close()
    return await normalize_media(target)


async def normalize_media(path: Path) -> Path:
    if path.suffix.lower() == ".gif":
        return path
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, _convert_to_gif, path)


def _convert_to_gif(path: Path) -> Path:
    gif_path = path.with_suffix(".gif")
    with Image.open(path) as source:
        frames = [frame.convert("RGBA") for frame in ImageSequence.Iterator(source)]
        if not frames:
            frames = [source.convert("RGBA")]
        first, *rest = frames
        duration = source.info.get("duration", 150)
        if rest:
            first.save(
                gif_path,
                format="GIF",
                save_all=True,
                append_images=rest,
                loop=0,
                duration=duration,
            )
        else:
            first.save(gif_path, format="GIF", loop=0, duration=duration)
    path.unlink(missing_ok=True)
    return gif_path
