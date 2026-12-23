// Run after Vite. This test is offline. It also works in a fresh checkout
// without the Blender working files or any of the reference photographs.
import assert from 'node:assert/strict'
import {readFile,readdir} from 'node:fs/promises'
import {createHash} from 'node:crypto'
import {gunzipSync} from 'node:zlib'
import {readCourt} from '../../src/c4/geometry.js'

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
const manifest=['arrival','original','daylight','windows','courtyard','shelter','sky']
for(const map of ['film','north','south','ground','probe'])manifest.push(map,map+'-lite')
const expected=manifest.map(k=>k+'.webp').concat('full.bin','lite.bin').sort()
assert.deepEqual(files.sort(),expected)
assert.deepEqual((await readdir(new URL('docs/c4/',root))).sort(),expected)
const chunks=(await readdir(new URL('docs/assets/',root))).filter(f=>f.endsWith('.js'))
const build=(await Promise.all(['docs/index.html',...chunks.map(k=>'docs/assets/'+k)].map(bytes))).join('\n')
const sizes={}
for(const file of files){
 const data=await bytes('public/c4/'+file)
 sizes[file]=data.length
 assert.ok(data.equals(await bytes('docs/c4/'+file)),file+' mismatched in docs')
 const digest=createHash('sha256').update(data).digest('hex').slice(0,12)
 assert.ok(build.includes('c4/'+file+'?v='+digest),file+' stale reference')
 if(file.endsWith('.webp'))assert.equal(data.toString('ascii',8,12),'WEBP',file)
}
let reference
for(const tier of ['full','lite']){
 const data=gunzipSync(await bytes('docs/c4/'+tier+'.bin'))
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
 for(const p of meta.parts){
  const {indices,position}=decode(p)
  assert.equal(indices.length%3,0)
  assert.ok(position.every(Number.isFinite))
  assert.ok(p.i.every(m=>m.length===12&&m.every(Number.isFinite)))
  triangles+=indices.length/3*Math.max(1,p.i.length)
 }
 const names=[tier+'.bin','arrival.webp','sky.webp',...['north','south','ground','probe','film'].map(k=>k+(tier==='lite'?'-lite':'')+'.webp')]
 const weight=names.reduce((s,f)=>s+sizes[f],0)
 if(reference){
  assert.deepEqual(meta.camera,reference.camera)
  assert.deepEqual(meta.grade,reference.grade)
  assert.ok(weight<reference.weight&&triangles<reference.triangles)
 }else reference={weight,triangles,camera:meta.camera,grade:meta.grade}
 console.log(tier,weight,'bytes for court assets,',triangles,'triangles including instances')
}
console.log('Checked both meshes, Blender pose, gate, grade, web assets, hashes and published copies.')
