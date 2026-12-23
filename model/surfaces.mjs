// Bake tileable slope and reflectance data for the GPU. Sources are the
// same CC0 Poly Haven materials used in model/c4, never the local album.
import sharp from 'sharp'
import {mkdir,readFile} from 'node:fs/promises'
import {resolve,join} from 'node:path'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import {readMaps} from '../src/c4/maps.js'

const root=fileURLToPath(new URL('../',import.meta.url))
const dir=resolve(root,process.env.WHU_C4_OUT||'output/c4-realism','assets')
const dest=join(root,'public/surfaces')
await mkdir(dest,{recursive:true})
const manifest=JSON.parse(await readFile(join(root,'model/c4/textures.json')))
const sources=new Map(manifest.map(it=>[it.name,it.sha256]))
async function channel(name,w){
 const data=await readFile(join(dir,name))
 if(sources.get(name)!==createHash('sha256').update(data).digest('hex'))throw Error('Unexpected asset '+name)
 return sharp(data).resize(w,w).greyscale().raw().toBuffer()
}
const clamp=(n,min,max)=>Math.min(max,Math.max(min,n))
const byte=v=>Math.round(clamp(v,0,255))
function stats(x){
 let sum=0,total=0
 for(const a of x){sum+=a;total+=a*a}
 const avg=sum/x.length
 return [avg,Math.sqrt(total/x.length-avg**2)]
}
async function texture(key,stem,res,width=1024){
 const input=k=>channel(stem+'_'+k+'_'+res+'k.jpg',width)
 const [pigment,relief]=await Promise.all([input('Diffuse'),input('Displacement')])
 const [mu,sigma]=stats(pigment),[,depth]=stats(relief)
 const color=Buffer.alloc(width*width*3)
 const h=(x,y)=>relief[(x&(width-1))+width*(y&(width-1))]
 for(let i=0;i<pigment.length;i++){
  const y=Math.floor(i/width),x=i-y*width
  // Keep brightness in luma and the two central differences in chroma.
  // The normal survives WebP's 2:1 chroma sampling and filtered mipmaps.
  const dx=clamp((h(x-1,y)-h(x+1,y))*47/depth,-76,76)
  const dz=clamp((h(x,y-1)-h(x,y+1))*47/depth,-76,76)
  const value=clamp(127.5+(pigment[i]-mu)*31/Math.max(5,sigma),39,219)
  color[i*3]=byte(value+dx)
  color[i*3+1]=byte(value-.509*dx-.194*dz)
  color[i*3+2]=byte(value+dz)
 }
 const info=await sharp(color,{raw:{width,height:width,channels:3}}).webp({quality:91,effort:5,smartSubsample:true})
  .toFile(join(dest,key+'.webp'))
 console.log(key,width,info.size)
}
await texture('road','asphalt_02',1)
await texture('limestone','concrete_floor_03',1)
await texture('render','painted_plaster_wall',1,512)
await texture('aggregate','concrete_floor_worn_02',2)
await texture('patina','concrete_floor_worn_001',2,512)
// The C4 display-referred sky was baked above the model in Cycles. The
// upper hemisphere and its matching orientation are shared at the gate.
const bytes=await readFile(join(root,'public/c4/maps.bin'))
const sky=readMaps(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength)).sky
const ctx=sharp(sky),{width,height}=await ctx.metadata()
await ctx.extract({left:0,top:0,width,height:Math.floor(height/2)}).webp({quality:95,effort:5})
 .toFile(join(dest,'sky.webp'))
