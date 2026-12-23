// Run after model/c4/export.py and bake.py. The normal Vite build reads
// the checked-in web assets and does not require a Blender installation.
import {readFile,writeFile,mkdir} from 'node:fs/promises'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {resolve,sep} from 'node:path'
import {gzipSync,gunzipSync} from 'node:zlib'
import sharp from 'sharp'
import {MeshoptSimplifier as simplifier} from 'meshoptimizer'
import {readCourt} from '../src/c4/geometry.js'
import {plateNames} from '../src/c4/maps.js'
import {cleanPlate} from './c4/jpeg.mjs'
const input=process.env.WHU_C4_OUT?pathToFileURL(resolve(process.env.WHU_C4_OUT)+sep):new URL('../output/c4-realism/',import.meta.url)
const output=new URL('../public/c4/',import.meta.url)
await mkdir(output,{recursive:true})
const totals={full:0,lite:0,extra:0}
async function save(name,data,tier){
 await writeFile(new URL(name,output),data)
 if(tier==='both'){totals.lite+=data.length;totals.full+=data.length}
 else totals[tier]+=data.length
 console.log(name,data.length)
}
await simplifier.ready
const source=await readFile(new URL('bakes/courtyard.gz',input))
const unzipped=gunzipSync(source)
const {meta,decode}=readCourt(unzipped.buffer.slice(unzipped.byteOffset,unzipped.byteOffset+unzipped.length))
const align=x=>(x+3)&~3

// Compact static geometry for phones. Never drop an entire window, door,
// wall segment or supporting column. Thin bicycle spokes can be simplified.
function compact(){
 const layers=[],chunks=[]
 let offset=0
 function push(arr){
  const bytes=Buffer.from(arr.buffer,arr.byteOffset,arr.byteLength)
  chunks.push(bytes,Buffer.alloc(align(bytes.length)-bytes.length))
  offset+=align(bytes.length)
 }
 for(const src of meta.parts){
  const {position,color,light,indices}=decode(src)
  const part={...src,off:offset}
  let triangles=new Uint32Array(indices)
  const tolerances={Cycle:[.12,.036],DrapeN:[.35,.034],DrapeS:[.35,.034],
   Enamel:[.19,.022],Pipe:[.62,.009],Bark:[.18,.061]}
  if(tolerances[part.m]&&triangles.length>4000){
   const [fraction,err]=tolerances[part.m]
   const target=3*Math.floor(triangles.length*fraction/3)
   const [reduced]=simplifier.simplify(triangles,position,3,target,err,['Prune','ErrorAbsolute'])
   if(reduced.length>0)triangles=reduced
  }
  if(part.m==='Leaves'&&part.i.length){
   // The tree generator uses four outer vertices per leaf. Retain every
   // second leaf with a wider silhouette, not half of each polygon.
   const picked=[]
   for(let f=0;f<triangles.length;f+=12){
    const stem=triangles[f]
    for(const j of [1,3,4])for(let d=0;d<3;d++){
     const k=(stem+j)*3+d
     position[k]=position[k]*1.35-position[stem*3+d]*.35
    }
    picked.push(...triangles.subarray(f,f+6))
   }
   triangles=new Uint32Array(picked)
  }
  const [remap,n]=simplifier.compactMesh(triangles)
  const q=new Uint16Array(n*3),c=new Uint8Array(n*3),l=new Uint8Array(n*2)
  for(let j=0;j<remap.length;j++){
   const k=remap[j]
   if(k>=n)continue
   for(let d=0;d<3;d++){
    const u=(position[3*j+d]-part.a[d])/(part.b[d]||1)
    // Leave structural surfaces at the original precision. Small props and
    // foliage can use a coarser grid and lighting palette at phone scale.
    const soft=['Leaves','Bark','Litter','Cycle','DrapeN','DrapeS','Meadow'].includes(part.m)
    const grid=soft&&part.b[d]>0?Math.min(64,2**Math.max(0,Math.floor(Math.log2(.006*65535/part.b[d])))):1
    q[n*d+k]=Math.min(65535,Math.max(0,Math.round(u*65535/grid)*grid))
    c[n*d+k]=soft?color[3*j+d]&252:color[3*j+d]
    if(d<2)l[n*d+k]=soft?Math.round(light[2*j+d]/17)*17:light[2*j+d]
   }
  }
  for(let d=0;d<3;d++)for(let j=n-1;j>0;j--)q[n*d+j]-=q[n*d+j-1]
  const delta=new Int32Array(triangles.length)
  let s=2
  for(let j=0;j<triangles.length;j++){
   delta[j]=triangles[j]-(triangles[j-1]||0)
   if(Math.abs(delta[j])>=32768)s=4
  }
  push(q);push(c);push(l);push(s===2?new Int16Array(delta):delta)
  layers.push({...part,s,n,k:triangles.length})
 }
 const head=Buffer.from(JSON.stringify({...meta,parts:layers}))
 const prefix=Buffer.alloc(align(4+head.length))
 prefix.writeUInt32LE(head.length)
 head.copy(prefix,4)
 const raw=Buffer.concat([prefix,...chunks])
 return gzipSync(raw,{level:9})
}
for(const [tier,bytes] of [['full',source],['lite',compact()]]){
 const raw=gunzipSync(bytes)
 const check=readCourt(raw.buffer.slice(raw.byteOffset,raw.byteOffset+raw.byteLength))
 let tris=0
 for(const part of check.meta.parts){
  const {indices}=check.decode(part)
  tris+=indices.length/3*Math.max(part.i.length,1)
 }
 console.log(tier,tris,'triangles including instances')
 await save(tier+'.bin',bytes,tier)
}
async function encode(file,key,w,quality,tier='extra'){
 const buf=await sharp(fileURLToPath(new URL(file,input)))
  .resize({width:w,withoutEnlargement:true}).webp({quality,effort:5}).toBuffer()
 await save(key+'.webp',buf,tier)
}
// Preserve the Cycles JPEG image stream without camera or filesystem tags.
// Only the low-power profile resizes and re-encodes the maps.
const sizes={ground:[2048,82],north:[1536,83],south:[1536,80],probe:[896,76],sky:[1280,84],film:[768,71]}
for(const tier of ['full','lite']){
 const header=Buffer.alloc(4+4*plateNames.length)
 header.write('WHU1')
 const parts=[]
 for(const [i,key] of plateNames.entries()){
  const source=await readFile(new URL('bakes/'+key+'.jpg',input))
  const [width,quality]=sizes[key]
  const data=tier==='full'?cleanPlate(source):await sharp(source).resize({width,withoutEnlargement:true}).webp({quality,effort:5}).toBuffer()
  if(tier==='full'){
   const pixels=jpeg=>sharp(jpeg,{ignoreIcc:true}).raw().toBuffer()
   const [a,b]=await Promise.all([pixels(source),pixels(data)])
   if(!a.equals(b))throw Error('Changed pixel data in '+key)
  }
  header.writeUInt32LE(data.length,4+4*i)
  parts.push(data)
 }
 await save((tier==='lite'?'maps-lite':'maps')+'.bin',Buffer.concat([header,...parts]),tier)
}
await encode('daylight.jpg','arrival',640,65,'both')
await encode(new URL('../renders/c4-walk.jpg',import.meta.url),'original',1920,87)
for(const [key,src] of Object.entries({daylight:'daylight',windows:'windows',shelter:'shelter',courtyard:'courtyard',east:'east'})){
 await encode(src+'.jpg',key,1920,87)
}
console.log('On-demand bytes',totals)
