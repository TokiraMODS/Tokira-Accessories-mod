import { defineConfig, searchForWorkspaceRoot } from 'vite';
import { fileURLToPath } from 'node:url';
import { resolve } from 'node:path';

const projectRoot = fileURLToPath(new URL('.', import.meta.url));

export default defineConfig({
  root: resolve(projectRoot, 'preview'),
  publicDir: resolve(projectRoot, 'preview/public'),
  server: {
    host: '0.0.0.0',
    port: 5173,
    strictPort: true,
    allowedHosts: true,
    fs: {
      allow: [searchForWorkspaceRoot(projectRoot)],
    },
  },
  preview: {
    host: '0.0.0.0',
    port: 4173,
    allowedHosts: true,
  },
  build: {
    outDir: resolve(projectRoot, 'preview/dist'),
    emptyOutDir: true,
    chunkSizeWarningLimit: 800,
  },
});
