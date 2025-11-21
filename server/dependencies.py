from functools import lru_cache
from pathlib import Path

from .config import settings
from .services.pixoo_client import PixooController
from .services.pomodoro import PomodoroManager
from .storage.local_store import LocalStore


def data_file() -> Path:
    return settings.data_root / "state.json"


@lru_cache(maxsize=1)
def get_store() -> LocalStore:
    return LocalStore(data_file())


@lru_cache(maxsize=1)
def get_pixoo_controller() -> PixooController:
    store = get_store()
    controller = PixooController(store.get_device_ip() or settings.device_ip)
    return controller


@lru_cache(maxsize=1)
def get_pomodoro_manager() -> PomodoroManager:
    return PomodoroManager(get_pixoo_controller(), get_store())
