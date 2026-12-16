import { defineConfig } from 'vite'

export default defineConfig({
  base: './',
  server: { watch: { ignored: ['**/output/**', '**/docs/**'] } },
  build: { outDir: 'docs', emptyOutDir: true, rollupOptions: { output: { manualChunks: { three: ['three'], shading: ['n8ao'] } } } }
})
