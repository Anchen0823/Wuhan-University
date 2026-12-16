import { defineConfig } from 'vite'
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'

// Keep the tree instance data and its GLB prototypes in sync after a Pages deploy.
const model = createHash('sha256')
for (const asset of ['campus.glb','groves.json']) model.update(readFileSync(new URL('./public/'+asset,import.meta.url)))

export default defineConfig({
  base: './',
  define: { __MODEL_REV__: JSON.stringify(model.digest('hex').slice(0,12)) },
  server: {
    watch: { ignored: ['**/output/**', '**/docs/**', '**/userImage/**','**/scratch/**'] },
    fs: { deny: ['.env','.env.*','*.{crt,pem}','**/.git/**','**/userImage/**','**/scratch/**','**/output/**'] }
  },
  build: { outDir: 'docs', emptyOutDir: true, rollupOptions: { output: { manualChunks: { three: ['three'], shading: ['n8ao'] } } } }
})
