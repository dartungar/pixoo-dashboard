import type { DeviceConfig, MediaItem, PomodoroConfig, PomodoroPreset, PomodoroStatus } from './types';

const API_BASE = import.meta.env.VITE_API_BASE ?? 'http://localhost:8000';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(init?.headers ?? {}),
    },
    ...init,
  });

  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Request to ${path} failed`);
  }
  return (await response.json()) as T;
}

export const api = {
  getDeviceConfig: () => request<DeviceConfig>('/device/'),
  updateDeviceConfig: (ip: string) =>
    request<DeviceConfig>('/device/', {
      method: 'PUT',
      body: JSON.stringify({ ip }),
    }),
  getPresets: () => request<PomodoroPreset[]>('/pomodoro/presets'),
  getPomodoroStatus: () => request<PomodoroStatus>('/pomodoro/status'),
  startPomodoro: (config: PomodoroConfig, label: string) =>
    request<PomodoroStatus>('/pomodoro/start', {
      method: 'POST',
      body: JSON.stringify({ config, label }),
    }),
  stopPomodoro: () =>
    request<PomodoroStatus>('/pomodoro/stop', {
      method: 'POST',
      body: '{}',
    }),
  listMedia: () => request<{ items: MediaItem[] }>('/display/'),
  showMedia: (filename: string) =>
    request<{ filename: string }>('/display/show', {
      method: 'POST',
      body: JSON.stringify({ filename }),
    }),
  uploadMedia: async (file: File) => {
    const form = new FormData();
    form.append('file', file);
    const response = await fetch(`${API_BASE}/display/upload`, {
      method: 'POST',
      body: form,
    });
    if (!response.ok) {
      throw new Error(await response.text());
    }
    return (await response.json()) as { filename: string };
  },
  streamPomodoro: (onMessage: (payload: PomodoroStatus) => void) => {
    const source = new EventSource(`${API_BASE}/pomodoro/stream`);
    const forward = (event: MessageEvent<string>) => {
      try {
        const data = JSON.parse(event.data) as PomodoroStatus;
        onMessage(data);
      } catch (error) {
        console.error('Failed to parse SSE payload', error);
      }
    };

    source.onmessage = (event) => forward(event as MessageEvent<string>);
    const namedEvents = ['snapshot', 'started', 'phase', 'tick', 'stopped', 'completed', 'heartbeat'];
    namedEvents.forEach((eventName) => {
      source.addEventListener(eventName, (event) => forward(event as MessageEvent<string>));
    });
    source.onerror = (event) => {
      console.warn('Pomodoro stream error', event);
    };
    return source;
  },
};
