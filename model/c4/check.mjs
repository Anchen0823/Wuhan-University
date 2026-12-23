import {shelterSnow} from '../../src/c4/roof-snow.js'
// Run after Vite. This test is offline. It also works in a fresh checkout
// without the Blender working files or any of the reference photographs.
import assert from 'node:assert/strict'
import {readFile,readdir} from 'node:fs/promises'
import {createHash} from 'node:crypto'
import {gunzipSync} from 'node:zlib'
import {readCourt} from '../../src/c4/geometry.js'
import {readMaps} from '../../src/c4/maps.js'
import {cleanPlate} from './jpeg.mjs'
import sharp from 'sharp'

const root=new URL('../../',import.meta.url)
const bytes=name=>readFile(new URL(name,root))
const json=async name=>JSON.parse(await bytes(name))
const views=await json('model/views.json')
const [eye,look,fov]=views.find(p=>p.id==='c4').walk
const route=await json('src/west-route.json')
const [x,y,z,a]=(await json('src/frames.json')).c4
const [rx,ry,rh]=route[0]
const u=(rx-x)*Math.cos(a)+(ry-y)*Math.sin(a)
const v=(ry-y)*Math.cos(a)-(rx-x)*Math.sin(a)
assert.ok(u>9&&u<15&&v> -21&&v< -16,'route must start inside the gate')
const files=await readdir(new URL('public/c4/',root))
const manifest=['arrival','original','daylight','windows','courtyard','shelter','east']
const expected=manifest.map(k=>k+'.webp').concat('full.bin','lite.bin','maps.bin','maps-lite.bin').sort()
assert.deepEqual(files.sort(),expected)
assert.deepEqual((await readdir(new URL('output/desktop/site/c4/',root))).sort(),expected)
const chunks=(await readdir(new URL('output/desktop/site/assets/',root))).filter(f=>f.endsWith('.js'))
const build=(await Promise.all(['output/desktop/site/index.html',...chunks.map(k=>'output/desktop/site/assets/'+k)].map(bytes))).join('\n')
const sizes={}
async function checkMetadata(buffer){
 const m=await sharp(buffer).metadata()
 assert.ok(!m.exif&&!m.icc&&!m.iptc&&!m.xmp&&!m.comments?.length,'unexpected metadata in courtyard texture')
}
for(const file of files){
 const data=await bytes('public/c4/'+file)
 sizes[file]=data.length
 assert.ok(data.equals(await bytes('output/desktop/site/c4/'+file)),file+' mismatched in desktop bundle')
 const digest=createHash('sha256').update(data).digest('hex').slice(0,12)
 assert.ok(build.includes('c4/'+file+'?v='+digest),file+' stale reference')
 if(file.endsWith('.webp')){
  assert.equal(data.toString('ascii',8,12),'WEBP',file)
  await checkMetadata(data)
 }
}
let reference
for(const tier of ['full','lite']){
 const data=gunzipSync(await bytes('output/desktop/site/c4/'+tier+'.bin'))
 const {meta,decode}=readCourt(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength))
 assert.equal(meta.grade.length,21)
 assert.ok(meta.grade.every(r=>r.length===61&&r.every(Number.isFinite)))
 assert.ok(Math.abs(z+meta.grade[Math.round(v+30)][Math.round(u+30)]-rh)<.15,'grade mismatch')
 assert.ok(meta.parts.some(p=>p.m==='North'&&p.core)&&meta.parts.some(p=>p.m==='South'&&p.core))
 assert.ok(meta.parts.some(p=>p.m==='Ground'&&p.core)&&meta.parts.some(p=>!p.core&&p.i.length))
 const shot=meta.camera['01'],dx=look[0]-eye[0],dy=look[1]-eye[1]
 const pose=[...eye,Math.atan2(dy,dx),Math.atan2(look[2]-eye[2],Math.hypot(dx,dy)),fov*Math.PI/180]
 pose.forEach((value,i)=>assert.ok(Math.abs(value-shot[i])<.0001,'default camera differs from Blender'))
 let triangles=0
 const {geometry,eaves}=shelterSnow(decode(meta.parts.find(p=>p.m==='Showcase'&&p.core)).position)
 assert.equal(eaves.length,5)
 assert.ok(eaves.every(e=>e.z>1&&e.w>1.81&&e.w<2.5),'unfitted shelter snow')
 assert.ok(eaves.every(e=>Math.abs(e.y+18.8)>e.w+1.44),'cap encroaches on gate approach')
 assert.ok(geometry.attributes.position.array.every(Number.isFinite))
 geometry.dispose()
 // The outer window lights have the same physical setback in both
 // meshes. Count each end bay once regardless of its sliding position.
 const lights=new Set()
 for(const p of meta.parts){
  const {indices,position}=decode(p)
  if(p.m==='Pane'&&p.core){
   for(let i=0;i<position.length;i+=3){
    const x=position[i],y=position[i+1],z=position[i+2]
    if(Math.abs(Math.abs(x)-29.22)>.045)continue
    const south=y< -20,offset=y+(south?38.67:0)
    const height=z-(south?.94:0)-1.355
    const level=Math.floor((height+.02)/3.19)
    if(Math.abs(Math.abs(offset)-5.07)<.62&&level>=0&&level<7&&height-3.19*level<1.49)
     lights.add([south,Math.sign(x),Math.sign(offset),level].join('/'))
   }
  }
  assert.equal(indices.length%3,0)
  assert.ok(position.every(Number.isFinite))
  assert.ok(p.i.every(m=>m.length===12&&m.every(Number.isFinite)))
  triangles+=indices.length/3*Math.max(1,p.i.length)
 }
 assert.equal(lights.size,56,'outer dormitory sash missing or moved')
 const maps=tier==='lite'?'maps-lite.bin':'maps.bin'
 const bundle=await bytes('output/desktop/site/c4/'+maps)
 const plates=readMaps(bundle.buffer.slice(bundle.byteOffset,bundle.byteOffset+bundle.byteLength))
 for(const map of Object.values(plates)){
  await checkMetadata(map)
  if(tier==='full')assert.ok(cleanPlate(map).equals(map),'non-image tags in a full-resolution texture')
  else assert.equal(Buffer.from(map).toString('ascii',8,12),'WEBP')
 }
 const names=[tier+'.bin','arrival.webp',maps]
 const weight=names.reduce((s,f)=>s+sizes[f],0)
 if(reference){
  assert.ok(reference.eaves.every((e,i)=>e.clone().sub(eaves[i]).length()<.04),'shelters moved between LODs')
  assert.deepEqual(meta.camera,reference.camera)
  assert.deepEqual(meta.grade,reference.grade)
  assert.ok(weight<reference.weight&&triangles<reference.triangles)
 }else reference={weight,triangles,camera:meta.camera,grade:meta.grade,eaves}
 console.log(tier,weight,'bytes for court assets,',triangles,'triangles including instances')
}
console.log('Checked both meshes, Blender pose, gate, grade, web assets, hashes and desktop copies.')
