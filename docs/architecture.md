# Architecture

## Overview
- **Backend**: FastAPI app (`server/`) that wraps the `pixoo` Python package. It stores device configuration in `data/state.json`, keeps uploaded media under `media/uploads`, and exposes REST + SSE endpoints.
- **Frontend**: Svelte PWA (`frontend/`) built with Vite, Tailwind, and the `vite-plugin-pwa` plugin. It subscribes to SSE events, calls the REST API, and offers device/config/media controls.
- **Docker**: `docker-compose.yml` builds both services. The API container mounts `./media/uploads` and `./data` to persist assets/config outside the container.

## Backend Modules
- `server/services/pixoo_client.py`: Thin async wrapper around the Pixoo client (text drawing, GIF display, buzzer).
- `server/services/pomodoro.py`: State machine with SSE fan-out. Handles auto-continue, progress ticks, Pixoo rendering, and chimes.
- `server/routes/*`: FastAPI routers that expose
  - `/device`: read/update Pixoo IP
  - `/pomodoro`: presets, start/stop, status, SSE stream
  - `/display`: upload/list/show GIFs & images
  - `/health`: simple readiness probe

## Persistence
- Device IP + last Pomodoro config stored via `LocalStore` (`data/state.json`).
- Uploaded media stored at `media/uploads` (bind-mounted volume). Files can be recalled by filename and immediately sent to Pixoo.

## SSE Contract
- Endpoint: `GET /pomodoro/stream`
- Events: `snapshot`, `started`, `phase`, `tick`, `heartbeat`, `completed`, `stopped`
- Payload: `PomodoroStatus` JSON `{ phase, label, started_at, ends_at, remaining_seconds, running }`
- Heartbeat interval configurable via `PIXOO_SSE_HEARTBEAT_INTERVAL` (default 15s).

## Frontend Flow
1. Load device config + presets on mount.
2. Subscribe to `/pomodoro/stream`; update local stores on each message.
3. Submit REST calls for start/stop/config/media actions.
4. Display remaining time, current phase, and quick preset buttons (25/5 & 50/15 by default).

## Docker Services
- `api`: builds `server/Dockerfile`, exposes `8000`, shares `media/uploads` and `data` volumes.
- `web`: builds `frontend/Dockerfile`, sets `VITE_API_BASE=http://api:8000` during build, serves static assets via `nginx` on port `4173`.

## Customisation Tips
- Add more presets by extending `PIXOO_PRESETS` via env (`pixoo.config.Settings`).
- Override `PIXOO_DEVICE_IP` in `.env` for default device discovery.
- Use HTTPS termination in front of the nginx container if deploying beyond LAN.
