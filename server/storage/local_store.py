from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Optional


class LocalStore:
    """Very small JSON-based persistence helper for config/settings."""

    def __init__(self, data_file: Path) -> None:
        self._file = data_file
        self._file.parent.mkdir(parents=True, exist_ok=True)
        if not self._file.exists():
            self._file.write_text("{}", encoding="utf-8")

    def _read(self) -> Dict[str, Any]:
        with self._file.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    def _write(self, payload: Dict[str, Any]) -> None:
        with self._file.open("w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2)

    def get(self, key: str, default: Any = None) -> Any:
        data = self._read()
        return data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        data = self._read()
        data[key] = value
        self._write(data)

    def get_device_ip(self) -> Optional[str]:
        return self.get("device_ip")

    def set_device_ip(self, ip: str) -> None:
        self.set("device_ip", ip)

    def get_last_config(self) -> Optional[Dict[str, Any]]:
        return self.get("last_config")

    def set_last_config(self, config: Dict[str, Any]) -> None:
        self.set("last_config", config)
