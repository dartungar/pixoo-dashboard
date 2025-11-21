<script lang="ts">
  import DeviceConfigForm from './components/DeviceConfigForm.svelte';
  import PomodoroControls from './components/PomodoroControls.svelte';
  import MediaUploader from './components/MediaUploader.svelte';
  import { pomodoroStatusStore } from './lib/stores';
  import { formatDuration } from './lib/time';
</script>

<main class="mx-auto max-w-5xl px-4 py-10 text-slate-100">
  <header class="mb-8 space-y-3">
    <p class="text-sm uppercase tracking-[0.3em] text-slate-500">Pixoo Dashboard</p>
    <h1 class="text-4xl font-bold">Pomodoro + Display Controller</h1>
    <p class="text-base text-slate-400">
      Configure your Pixoo 64, sync Pomodoro cycles with the display, stream GIFs, and stay on track with
      live updates delivered over SSE.
    </p>
  </header>

  <section class="status">
    <div>
      <p class="text-sm text-slate-400">Current Phase</p>
      <p class="text-2xl font-semibold capitalize">{$pomodoroStatusStore.phase}</p>
    </div>
    <div>
      <p class="text-sm text-slate-400">Remaining</p>
      <p class="text-3xl font-bold tracking-wide">{formatDuration($pomodoroStatusStore.remaining_seconds)}</p>
    </div>
    <div>
      <p class="text-sm text-slate-400">Label</p>
      <p class="text-xl font-medium">{$pomodoroStatusStore.label ?? '—'}</p>
    </div>
  </section>

  <div class="grid gap-6 lg:grid-cols-2">
    <DeviceConfigForm />
    <PomodoroControls />
  </div>

  <div class="mt-6">
    <MediaUploader />
  </div>
</main>

<style>
  .status {
    @apply mb-8 grid gap-4 rounded-3xl border border-slate-800 bg-gradient-to-r from-slate-900/90 to-slate-900/50 p-6 shadow-inner shadow-black/40 sm:grid-cols-3;
  }
</style>
