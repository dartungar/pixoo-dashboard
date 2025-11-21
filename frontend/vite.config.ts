import { defineConfig } from 'vite';
import { svelte } from '@sveltejs/vite-plugin-svelte';
import { VitePWA } from 'vite-plugin-pwa';

const pwaManifest = {
  name: 'Pixoo Dashboard',
  short_name: 'Pixoo',
  display: 'standalone',
  start_url: '/',
  background_color: '#0f172a',
  theme_color: '#0ea5e9',
  icons: [
    {
      src: '/icons/icon-192.png',
      sizes: '192x192',
      type: 'image/png',
    },
    {
      src: '/icons/icon-512.png',
      sizes: '512x512',
      type: 'image/png',
    }
  ]
};

export default defineConfig({
  plugins: [
    svelte(),
    VitePWA({
      registerType: 'autoUpdate',
      includeAssets: ['favicon.ico'],
      manifest: pwaManifest,
    })
  ],
  server: {
    host: '0.0.0.0',
    port: 5173,
  }
});
