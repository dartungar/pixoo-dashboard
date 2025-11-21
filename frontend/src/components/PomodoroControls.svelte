<script lang="ts">
  import { onDestroy, onMount } from 'svelte';
  import { api } from '../lib/api';
  import { pomodoroStatusStore, presetsStore } from '../lib/stores';
  import { formatDuration } from '../lib/time';
  import type { PomodoroPreset } from '../lib/types';

  let workMinutes = 25;
  let restMinutes = 5;
  let label = 'Focus';
  let autoContinue = true;
  let busyStart = false;
  let busyStop = false;
  let errorMessage = '';
  let source: EventSource | null = null;

  onMount(async () => {
    await Promise.all([loadPresets(), loadStatus()]);
    source = api.streamPomodoro((payload) => {
      pomodoroStatusStore.set(payload);
    });
  });

  onDestroy(() => {
    source?.close();
  });

  async function loadStatus() {
    try {
      const status = await api.getPomodoroStatus();
      pomodoroStatusStore.set(status);
    } catch (error) {
      console.warn('Unable to load status', error);
    }
  }

  async function loadPresets() {
    try {
      const presets = await api.getPresets();
      presetsStore.set(presets);
    } catch (error) {
      console.warn('Failed to load presets', error);
    }
  }

  function applyPreset(preset: PomodoroPreset) {
    workMinutes = preset.work_minutes;
    restMinutes = preset.rest_minutes;
  }

  async function startTimer() {
    busyStart = true;
    errorMessage = '';
    try {
      const status = await api.startPomodoro(
        {
          work_minutes: workMinutes,
          rest_minutes: restMinutes,
          auto_continue: autoContinue,
        },
        label
      );
      pomodoroStatusStore.set(status);
    } catch (error) {
      errorMessage = error instanceof Error ? error.message : 'Failed to start timer.';
    } finally {
      busyStart = false;
    }
  }

  async function stopTimer() {
    busyStop = true;
    errorMessage = '';
    try {
      const status = await api.stopPomodoro();
      pomodoroStatusStore.set(status);
    } catch (error) {
      errorMessage = error instanceof Error ? error.message : 'Failed to stop timer.';
    } finally {
      busyStop = false;
    }
  }
</script>

<section class="card">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <h2 class="text-xl font-semibold">Pomodoro</h2>
      <div class="flex gap-2 text-sm text-slate-400">
        <span class="uppercase">Phase: {$pomodoroStatusStore.phase}</span>
        <span>{formatDuration($pomodoroStatusStore.remaining_seconds)}</span>
    </div>
  </div>

  <div class="mt-4 grid gap-3 sm:grid-cols-2">
    <label class="text-sm font-medium text-slate-300">Work (minutes)
      <input type="number" min="1" max="240" bind:value={workMinutes} class="input" />
    </label>
    <label class="text-sm font-medium text-slate-300">Rest (minutes)
      <input type="number" min="1" max="240" bind:value={restMinutes} class="input" />
    </label>
  </div>

  <label class="mt-3 block text-sm font-medium text-slate-300">Label
    <input type="text" bind:value={label} maxlength="32" class="input" />
  </label>

  <label class="mt-3 inline-flex items-center gap-2 text-sm text-slate-300">
    <input type="checkbox" bind:checked={autoContinue} />
    Auto-continue cycles
  </label>

  <div class="mt-4 flex flex-wrap gap-2">
    {#each $presetsStore as preset}
      <button class="chip" type="button" on:click={() => applyPreset(preset)}>
        {preset.name}: {preset.work_minutes}/{preset.rest_minutes}
      </button>
    {/each}
  </div>

  <div class="mt-5 flex gap-3">
    <button class="btn flex-1" on:click={startTimer} disabled={busyStart}>
      {busyStart ? 'Starting…' : 'Start'}
    </button>
    <button class="btn-outline flex-1" on:click={stopTimer} disabled={busyStop}>
      {busyStop ? 'Stopping…' : 'Stop'}
    </button>
  </div>

  {#if errorMessage}
    <p class="mt-3 text-sm text-rose-400">{errorMessage}</p>
  {/if}
</section>

<style>
  .card {
    @apply rounded-2xl bg-slate-900/70 p-5 shadow-xl shadow-black/30;
  }
  .input {
    @apply mt-1 w-full rounded-lg border border-slate-700 bg-slate-800/80 px-3 py-2 text-slate-100 focus:border-sky-400 focus:outline-none;
  }
  .btn {
    @apply rounded-lg bg-emerald-500 px-4 py-2 font-semibold text-white transition hover:bg-emerald-400 disabled:bg-emerald-900;
  }
  .btn-outline {
    @apply rounded-lg border border-slate-600 px-4 py-2 font-semibold text-white hover:border-slate-400;
  }
  .chip {
    @apply rounded-full border border-slate-600 px-3 py-1 text-sm text-slate-200 hover:border-sky-400;
  }
</style>
