import { defineConfig } from 'vite'
import { createHash } from 'node:crypto'
import { readFileSync, readdirSync } from 'node:fs'

// Use the content of each district as its own cache key. Unchanged districts
// remain cached when a different part of campus is rebuilt.
const assets={}
const zones=readdirSync(new URL('./public/zones/',import.meta.url)).filter(f=>f.endsWith('.glb'))
for(const file of ['campus.glb','groves.json',...zones.map(f=>'zones/'+f)]){
  const data=readFileSync(new URL('./public/'+file,import.meta.url))
  const digest=createHash('sha256').update(data).digest('hex').slice(0,12)
  assets[file.replace(/^zones\//,'').split('.')[0]]={url:'./'+file+'?v='+digest,bytes:data.length}
}

export default defineConfig({
  base: './',
  plugins: [{
    name:'preload-campus-base',
    transformIndexHtml(){
      return ['campus','groves'].map(key=>({
        tag:'link',attrs:{rel:'preload',as:'fetch',crossorigin:'anonymous',href:assets[key].url},injectTo:'head'
      }))
    }
  }],
  define: { __CAMPUS_ASSETS__: JSON.stringify(assets) },
  server: {
    watch: { ignored: ['**/output/**', '**/docs/**', '**/userImage/**','**/scratch/**'] },
    fs: { deny: ['.env','.env.*','*.{crt,pem}','**/.git/**','**/userImage/**','**/scratch/**','**/output/**'] }
  },
  build: { outDir: 'docs', emptyOutDir: true, rollupOptions: { output: { manualChunks: { three: ['three'], shading: ['n8ao'] } } } }
})
