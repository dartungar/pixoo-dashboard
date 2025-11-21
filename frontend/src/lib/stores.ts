import { writable } from 'svelte/store';
import type { DeviceConfig, MediaItem, PomodoroPreset, PomodoroStatus } from './types';

export const deviceStore = writable<DeviceConfig>({ ip: null });
export const pomodoroStatusStore = writable<PomodoroStatus>({
  phase: 'idle',
  label: null,
  started_at: null,
  ends_at: null,
  remaining_seconds: 0,
  running: false,
});
export const presetsStore = writable<PomodoroPreset[]>([]);
export const mediaStore = writable<MediaItem[]>([]);
