export type Phase = 'idle' | 'work' | 'rest';

export interface PomodoroStatus {
  phase: Phase;
  label: string | null;
  started_at: string | null;
  ends_at: string | null;
  remaining_seconds: number;
  running: boolean;
}

export interface PomodoroConfig {
  work_minutes: number;
  rest_minutes: number;
  auto_continue: boolean;
}

export interface PomodoroPreset {
  name: string;
  work_minutes: number;
  rest_minutes: number;
}

export interface DeviceConfig {
  ip: string | null;
}

export interface MediaItem {
  name: string;
  size: number;
}
