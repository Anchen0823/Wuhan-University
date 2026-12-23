// Periodic boot tracks in compacted snow. 16 px across a typical toe.
// Paths wrap on a torus. Only the pressure field is stored in the client.
import sharp from 'sharp'
import {mkdir,writeFile} from 'node:fs/promises'
import {prng} from '../src/leaves.js'

const r=prng(879734)
const length=9.18, n=1536, m=n/length
const depth=new Float32Array(n*n)
const clamp=t=>Math.max(0,Math.min(t,1))
function shoe(x,y,heading,side,scale,weight,slip){
 const h=Math.cos(heading),k=Math.sin(heading)
 const px=x*m,py=y*m
 const radius=Math.ceil((.168*scale+slip)*m)
 const first=Math.floor(px)-radius,last=Math.ceil(px)+radius
 const v=1/(m*scale)
 for(let j=Math.floor(py)-radius;j<=Math.ceil(py)+radius;j++){
  const row=((j%n+n)%n)*n
  for(let i=first;i<=last;i++){
   const dx=(i-px)*v,dy=(j-py)*v
   const u=(dy*h-dx*k)*side,b=dx*h+dy*k
   const forehead=(u-.005-b*.036)/.054
   const t=1-Math.hypot(forehead,(b-.053)/.084)
   const heel=1-Math.hypot((u+.004)/.041,(b+.082)/.052)
   const mid=1-Math.hypot((u+.015)/.023,(b+.015)/.064)
   const drag=1-Math.hypot(u/.043,(b+.072+slip*.5)/(.059+slip*.5))
   if(Math.max(t,heel,mid,drag)<-.05)continue
   const lug=.91-.14*Math.cos((b+Math.abs(u)*.38)*257)
   const q=Math.max(Math.max(heel,t)*5.7,2*mid)
   const p=weight*Math.max(clamp(q)*lug,.57*clamp(drag*2.25))
   const id=row+(i+n*4)%n
   depth[id]=Math.min(1,Math.max(depth[id],p)+.15*Math.min(depth[id],p))
  }
 }
}
for(let j=0;j<81;j++){
 const compact=r(.59,1),size=r(.882,1.12),step=r(.43,.762)
 let a=r(-Math.PI,Math.PI),x=r(0,length),y=r(0,length)
 for(let i=0;i<15;i++){
  const side=i%2?1:-1
  const sw=side*r(.06,.122)
  shoe(x-sw*Math.sin(a),y+sw*Math.cos(a),a+r(-.04,.21)*side,side,size,
   compact*r(.67,1.18),r()<.31?r(.01,.177):0)
  a+=r(-.26,.26)
  x+=step*Math.cos(a)
  y+=step*Math.sin(a)
 }
}
const bytes=Buffer.from(depth.map(v=>Math.round(255*v)))
const folder=new URL('../public/surfaces/',import.meta.url)
await mkdir(folder,{recursive:true})
const file=new URL('pressure.webp',folder)
const data=await sharp(bytes,{raw:{width:n,height:n,channels:1}})
 .webp({quality:90,effort:5}).toBuffer()
await writeFile(file,data)
console.log('Footfall mask',n,data.length)
