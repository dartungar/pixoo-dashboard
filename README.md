# Pixoo Dashboard

Local-first PWA plus FastAPI backend to drive a Divoom Pixoo 64. Configure the device IP, run Pomodoro timers with SSE updates, and push GIFs/images that stay on disk via a shared volume.

## Features
- FastAPI backend wrapping the [`pixoo`](https://github.com/SomethingWithComputers/pixoo) library
- SSE stream for real-time Pomodoro updates with built-in Pixoo chimes on work/rest transitions
- Media upload endpoint that persists files under `media/uploads/` and immediately displays them
- Svelte + Vite PWA frontend with Tailwind styling
- Docker Compose stack for one-command local deployment

## Prerequisites
- Python 3.11+
- Node.js 20+
- Docker Desktop (optional but recommended)

## Backend (FastAPI)
```bash
cd server
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .
uvicorn server.app:app --reload
```
The API listens on `http://127.0.0.1:8000` by default.

## Frontend (Svelte PWA)
```bash
cd frontend
npm install
npm run dev -- --host
```
The dev server runs on `http://localhost:5173` and expects the backend at `http://localhost:8000`. Override with `VITE_API_BASE`.

## Docker Compose
1. Copy `.env.example` to `.env` and set `PIXOO_DEVICE_IP` if you want a default.
2. Run `docker compose up --build`.

The backend is exposed on `localhost:8000`, the PWA on `localhost:4173`. Uploaded media is stored in the host `media/uploads/` folder and shared with the container.

## Repository Layout
```
server/     FastAPI project, pixoo integration, SSE
frontend/   Vite + Svelte PWA
media/      Uploaded files (gitignored except for placeholder)
data/       JSON persistence for device configuration
```

See `docs/architecture.md` for detailed API routes and data flow.
