<script lang="ts">
  import { onMount } from 'svelte';
  import { api } from '../lib/api';
  import { mediaStore } from '../lib/stores';

  let uploading = false;
  let message = '';

  onMount(loadMedia);

  async function loadMedia() {
    try {
      const result = await api.listMedia();
      mediaStore.set(result.items);
    } catch (error) {
      console.warn('Failed to load media', error);
    }
  }

  async function handleUpload(event: Event) {
    const input = event.target as HTMLInputElement;
    const file = input.files?.[0];
    if (!file) return;
    uploading = true;
    message = '';
    try {
      const { filename } = await api.uploadMedia(file);
      message = `${filename} sent to Pixoo.`;
      await loadMedia();
    } catch (error) {
      message = error instanceof Error ? error.message : 'Upload failed.';
    } finally {
      uploading = false;
      input.value = '';
    }
  }

  async function showFile(name: string) {
    try {
      const result = await api.showMedia(name);
      message = `${result.filename} displayed.`;
      await loadMedia();
    } catch (error) {
      message = error instanceof Error ? error.message : 'Display failed.';
    }
  }
</script>

<section class="card">
  <div class="flex items-center justify-between">
    <h2 class="text-xl font-semibold">Media</h2>
    <label class="btn cursor-pointer">
      <input type="file" class="hidden" accept="image/*" on:change={handleUpload} />
      {uploading ? 'Uploading…' : 'Upload'}
    </label>
  </div>
  {#if message}
    <p class="mt-2 text-sm text-emerald-400">{message}</p>
  {/if}
  <ul class="mt-4 space-y-2">
    {#if $mediaStore.length === 0}
      <li class="text-sm text-slate-500">No files yet.</li>
    {:else}
      {#each $mediaStore as item}
        <li class="flex items-center justify-between rounded-lg border border-slate-800 px-3 py-2 text-sm">
          <span>{item.name}</span>
          <button class="btn-outline" on:click={() => showFile(item.name)}>Show</button>
        </li>
      {/each}
    {/if}
  </ul>
</section>

<style>
  .card {
    @apply rounded-2xl bg-slate-900/70 p-5 shadow-xl shadow-black/30;
  }
  .btn {
    @apply rounded-lg bg-sky-500 px-3 py-1 text-sm font-semibold text-white hover:bg-sky-400;
  }
  .btn-outline {
    @apply rounded-lg border border-slate-600 px-3 py-1 text-sm hover:border-sky-400;
  }
</style>
