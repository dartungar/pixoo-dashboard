<script lang="ts">
  import { onMount } from 'svelte';
  import { deviceStore } from '../lib/stores';
  import { api } from '../lib/api';

  let ip = '';
  let statusMessage = '';
  let busy = false;

  onMount(async () => {
    try {
      const config = await api.getDeviceConfig();
      deviceStore.set(config);
      ip = config.ip ?? '';
    } catch (error) {
      console.error(error);
    }
  });

  async function saveConfig() {
    busy = true;
    statusMessage = '';
    try {
      const updated = await api.updateDeviceConfig(ip);
      deviceStore.set(updated);
      statusMessage = 'Device saved.';
    } catch (error) {
      statusMessage = error instanceof Error ? error.message : 'Failed to save device.';
    } finally {
      busy = false;
    }
  }
</script>

<section class="card">
  <div class="flex items-center justify-between">
    <h2 class="text-xl font-semibold">Pixoo Device</h2>
    <span class="text-sm text-slate-400">{$deviceStore.ip ?? 'Not configured'}</span>
  </div>
  <label class="mt-3 block text-sm font-medium text-slate-300">Device IP</label>
  <input
    class="input"
    type="text"
    bind:value={ip}
    placeholder="192.168.0.120"
  />
  <button class="btn mt-4" on:click|preventDefault={saveConfig} disabled={busy || !ip}>
    {busy ? 'Saving…' : 'Save'}
  </button>
  {#if statusMessage}
    <p class="mt-2 text-sm text-emerald-400">{statusMessage}</p>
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
    @apply rounded-lg bg-sky-500 px-4 py-2 font-semibold text-white transition hover:bg-sky-400 disabled:bg-sky-900;
  }
</style>
