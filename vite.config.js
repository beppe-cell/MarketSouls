import { defineConfig } from 'vite';
// publicDir: i GLB vengono serviti e copiati cosi' come sono, accanto a index.html
export default defineConfig({ base: './', publicDir: 'assets', build: { target: 'es2022', chunkSizeWarningLimit: 2000, assetsInlineLimit: 0 } });
