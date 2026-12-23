import { defineConfig } from 'vite'
import { useLite } from './src/c4/quality.js'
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

const court={}
for(const file of readdirSync(new URL('./public/c4/',import.meta.url))){
  if(!/\.(webp|bin)$/.test(file))continue
  const data=readFileSync(new URL('./public/c4/'+file,import.meta.url))
  const digest=createHash('sha256').update(data).digest('hex').slice(0,12)
  court[file.split('.')[0]]={url:'./c4/'+file+'?v='+digest,bytes:data.length}
}

export default defineConfig({
  base: './',
  plugins: [{
    name:'preload-visible-district',
    transformIndexHtml(){
      // A fragment never reaches Pages. Choose preloads in the browser so
      // a cold courtyard visit does not transfer the whole campus base.
      const base=['campus','groves'].map(key=>assets[key].url)
      const critical=(lite=false)=>[lite?'lite':'full',lite?'ground-lite':'ground',lite?'north-lite':'north'].map(k=>court[k].url)
      return [{tag:'script',injectTo:'head',children:`
        (()=>{
        let files=${JSON.stringify(base)}
        if((!location.hash || location.hash.startsWith('#c4/walk')) && new URLSearchParams(location.search).get('season')!=='winter'){
          const lite=(${useLite.toString()})()
          files=lite?${JSON.stringify(critical(true))}:${JSON.stringify(critical())}
          document.documentElement.dataset.tier=lite?'lite':'full'
          const cover=document.createElement('link')
          cover.rel='preload';cover.as='image';cover.href='${court.arrival.url}'
          document.head.appendChild(cover)
          document.documentElement.classList.add('arrival')
          document.documentElement.style.setProperty('--arrival','url("'+cover.href+'")')
        }
        for(const url of files){
          const link=document.createElement('link')
          link.rel='preload';link.as='fetch';link.crossOrigin='anonymous';link.href=url
          document.head.appendChild(link)
        }
        })()`}]
    }
  }],
  define: { __CAMPUS_ASSETS__: JSON.stringify(assets), __COURT_ASSETS__: JSON.stringify(court) },
  server: {
    watch: { ignored: ['**/output/**', '**/docs/**', '**/userImage/**','**/scratch/**'] },
    fs: { deny: ['.env','.env.*','*.{crt,pem}','**/.git/**','**/userImage/**','**/scratch/**','**/output/**'] }
  },
  build: { outDir: 'docs', emptyOutDir: true, rollupOptions: { output: { manualChunks: { three: ['three'], shading: ['n8ao'] } } } }
})
