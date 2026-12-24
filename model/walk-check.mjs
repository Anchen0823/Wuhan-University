// Reproduce the client's ground queries from the published meshopt files.
// Runs without Blender, any browser profile or the local photo album.
import {readFile} from 'node:fs/promises'
import {gunzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
import {NodeIO} from '@gltf-transform/core'
import {ALL_EXTENSIONS} from '@gltf-transform/extensions'
import {MeshoptDecoder} from 'meshoptimizer'
import * as T from 'three'
import {spatialIndex,prepareIndex} from '../src/terrain.js'
import {fieldPlane} from '../src/field.js'
import {readCourt} from '../src/c4/geometry.js'
import {walker} from '../src/c4/walk.js'
import {world} from '../src/c4/frame.js'
import {pedestrian,eyeHeight} from '../src/pedestrian.js'
import {along,length,sample,nearest} from '../src/route.js'

const data=path=>readFile(new URL('../'+path,import.meta.url))
const json=async path=>JSON.parse(await data(path))
const mesh=gunzipSync(await data('public/c4/full.bin'))
const {meta,decode}=readCourt(mesh.buffer.slice(mesh.byteOffset,mesh.byteOffset+mesh.byteLength))
const court=walker(meta,decode(meta.parts.find(p=>p.core&&p.m==='Ground')))
const frames=await json('src/frames.json'),route=await json('src/west-route.json')
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder})
await MeshoptDecoder.ready
function checkRoadCoordinates(doc){
 // Compression must not flatten the cross section, move the centreline
 // off the road or blend different path types into one noisy intersection.
 const covered=new Map()
 for(const n of doc.getRoot().listNodes()){
  if(!n.getName().startsWith('西区步道 · 国软至星湖'))continue
  for(const p of n.getMesh()?.listPrimitives()||[]){
   const kind=p.getMaterial().getName()
   if(!['Bitumen','FootSlab','Drain','Marking'].includes(kind))continue
   const uv=p.getAttribute('TEXCOORD_0')
   assert(uv&&uv.getCount()===p.getAttribute('POSITION').getCount(),kind+' lost grade coordinates')
   const coords=[],bands=new Set()
   for(let i=0;i<uv.getCount();i++){
    const [u,v]=uv.getElement(i,[])
    const band=Math.floor(v*4)
    if(u<.001){coords.push(-1);continue}
    const w=(u-.5)*8,d=(v*4-band)*192-.5
    assert(band>=0&&band<4&&Math.abs(w)<3.46&&d>-.01&&d<191)
    if(kind==='Bitumen'||kind==='FootSlab'){
     const span=[2.438,3.33,3.33,1.645][band]
     assert(Math.abs(w)<.001||Math.abs(Math.abs(w)-span)<.081)
    }
    coords.push(band)
    bands.add(band)
   }
   const ix=p.getIndices().getArray()
   for(let i=0;i<ix.length;i+=3){
    assert(coords[ix[i]]===coords[ix[i+1]]&&coords[ix[i]]===coords[ix[i+2]])
   }
   covered.set(kind,[...bands].sort().join(''))
  }
 }
 for(const [kind,bands] of [['Bitumen','012'],['Drain','012'],['FootSlab','3'],['Marking','0123']])
  assert.equal(covered.get(kind),bands,'road materials do not match the fitted strips')
}
async function load(file){
 const doc=await io.readBinary(await data('public/'+file+'.glb'))
 if(file==='zones/west')checkRoadCoordinates(doc)
 const list=[]
 for(const n of doc.getRoot().listNodes()){
  for(const p of n.getMesh()?.listPrimitives()||[]){
   const kind=p.getMaterial().getName(),name=n.getName()
   if(file==='campus'&&kind!=='Relief'||name.startsWith('Grove_'))continue
   const position=p.getAttribute('POSITION'),g=new T.BufferGeometry()
   g.setAttribute('position',new T.BufferAttribute(position.getArray(),3,position.getNormalized()))
   if(p.getIndices())g.setIndex(new T.BufferAttribute(p.getIndices().getArray(),1))
   const mesh=new T.Mesh(g)
   mesh.name=name
   mesh.material.name=kind
   mesh.matrixWorld.fromArray(n.getWorldMatrix())
   if(kind==='Track'&&name.startsWith('竹园操场')){
    mesh.matrixAutoUpdate=false
    mesh.matrix.copy(mesh.matrixWorld)
    mesh.geometry=fieldPlane(mesh)
   }
   list.push(mesh)
  }
 }
 return list
}
const initial=[...await load('campus'),...await load('zones/west'),...await load('zones/info')]
const camera=new T.PerspectiveCamera()
const index=process.argv.includes('--stress')
 ?await prepareIndex(initial,camera,()=>Promise.resolve()):spatialIndex(initial,camera)
index.trunks(await json('public/groves.json'))
for(const zone of ['lake','street','track'])index.append(await load('zones/'+zone))
const fmt=x=>Number(x.toFixed(3))
const verbose=process.argv.includes('--report')
function report(x,z,y){
 const base=index.ground(x,z),h=index.floorAt(x,z)
 return [fmt(x),fmt(z),fmt(base),fmt(h),fmt(y-h),index.blocked(x,z,h)?'BLOCKED':'']
}
if(verbose){
 console.log('view / east / south / relief / surface / eye clearance / collision')
 for(const p of await json('model/views.json')){
  for(const mode of ['walk','detail']){
   if(!p[mode])continue
   const [x,y,z,t]=frames[p.frame],[[a,b,c]]=p[mode]
   console.log(p.id,mode,...report(x+a*Math.cos(t)-b*Math.sin(t),-y-b*Math.cos(t)-a*Math.sin(t),z+c))
  }
 }
 for(const x of [12,24,28.8,29.6,30,31,32]){
  const p=world(new T.Vector3(x,-18.7,0))
  console.log('gate',x,...report(p.x,p.z,court.ground(p.x,p.z)))
 }
}
let distance=0,count=0,obstacles=[],maximum=0,minEye=100,maxEye=0,prev,block,water=0
for(let i=1;i<route.length;i++){
 const [a,b,c]=route[i-1],[u,v,w]=route[i]
 const d=Math.hypot(u-a,v-b),n=Math.ceil(d/.05)
 for(let k=0;k<n;k++){
  const x=T.MathUtils.lerp(a,u,k/n),z=-T.MathUtils.lerp(b,v,k/n),m=distance+k*d/n
  const h=index.floorAt(x,z),cam=T.MathUtils.lerp(c,w,k/n)+1.79
  if(!Number.isFinite(h)){water++;continue}
  count++
  if(index.blocked(x,z,h)){
   if(!block){
    obstacles.push(block={from:fmt(m),p:[fmt(x),fmt(z)],h:fmt(h)})
    if(verbose)index.blocked(x,z,h,w=>console.log('wall',x,z,w))
   }
   block.to=fmt(m)
  }else block=null
  maximum=Math.max(maximum,Math.abs(h-(prev??h)))
  if(Math.abs(h-(prev??h))>.28&&verbose)console.log('discontinuity',fmt(m),fmt(prev),fmt(h))
  prev=h
  minEye=Math.min(minEye,cam-h);maxEye=Math.max(maxEye,cam-h)
 }
 distance+=d
}
console.log({length:fmt(distance),count,obstacles,water,maximum:fmt(maximum),oldEyes:[fmt(minEye),fmt(maxEye)]})
assert.equal(water,0)
assert.equal(obstacles.length,0,'automatic route must clear walls, rails and props')
assert.ok(maximum<.205,'there is an abrupt step on the west route')
const feet=pedestrian(()=>index,()=>court,()=>{})
const ground=(x,z)=>feet.sample(x,z,false)
let min=Infinity,max=0,change=0,old
for(let d=0;d<length;d+=.037){
 const [x,y,z]=along(d,1.6,ground,0,0,true)
 const clearance=y-ground(x,z)
 min=Math.min(min,clearance);max=Math.max(max,clearance)
 change=Math.max(change,Math.abs(y-(old??y)))
 old=y
 assert.ok(clearance>=1.49&&clearance<1.89,'route failed at '+d)
}
console.log('Guided eye',fmt(min),fmt(max),'m above mesh; max vertical change per 37mm:',fmt(change))
const tests=[]
function walk(name,points,reverse=false){
 if(reverse)points=points.slice().reverse()
 feet.reset()
 const path=points.map(([x,y])=>new T.Vector3(x,0,-y))
 const eye=path[0].clone(),target=eye.clone().add(new T.Vector3(0,1,-16))
 eye.y=ground(eye.x,eye.z)+eyeHeight
 const base=eye.clone(),look=target.clone().sub(eye)
 let travel=0,lowest=10,highest=0
 for(let i=1;i<path.length;i++){
  const delta=path[i].clone().sub(path[i-1])
  const n=Math.ceil(delta.length()/.055)
  travel+=delta.length()
  delta.divideScalar(n)
  for(let k=0;k<n;k++){
   const east=eye.x,south=eye.z
   feet.move(eye,target,delta,1/30)
   if(verbose&&Math.hypot(eye.x-east-delta.x,eye.z-south-delta.z)>.001)
    console.log('Deflected',name,reverse,...[east,south,eye.y,ground(east,south),ground(east+delta.x,south+delta.z)].map(fmt))
   const check=eye.y-ground(eye.x,eye.z)
   lowest=Math.min(lowest,check);highest=Math.max(highest,check)
   assert.ok(check>1.49&&check<1.87,name+' lost footing at '+[eye.x,eye.z])
  }
  if(Math.hypot(eye.x-path[i].x,eye.z-path[i].z)>.012){
   console.log('Blocked',name,reverse,i,report(eye.x,eye.z,eye.y),path[i].toArray())
   return false
  }
 }
 assert.ok(target.sub(eye).distanceTo(look)<1e-6,name+' changed pitch')
 tests.push({name,reverse,m:fmt(travel),gain:fmt(eye.y-base.y),low:fmt(lowest),high:fmt(highest)})
 return true
}
const roads=(await json('model/map.json')).roads
const way=id=>roads.find(row=>row[0]===id)[3]
const crossing=[...way(122625902).slice().reverse(),frames.xinghu.slice(0,2),...way(1495928519).slice().reverse()]
const checks=[
 ['residence to track',route],
 ['field curve',way(1495934706)],
 ['third road west lane',[[-740.67,-1142.25],[-740.8,-1122.88],[-740.965,-1103.57]]],
 ['third road east lane',[[-739.114,-1142.25],[-739.174,-1122.88],[-739.41,-1103.57]]],
 ...[
  ['east court',[[26.43,-16.79],[26.85,-21.61],[26.85,-26.61],[28.43,-26.61]]],
  ['north apron',[[25,-17.34],[25,-10.81],[26.55,-10.81]]],
  ['door strips',[[-17.87,-11.5],[-17.87,-19],[11.39,-19],[11.39,-27.42]]]
 ].map(([label,line])=>[label,line.map(([x,y])=>{
  const p=world(new T.Vector3(x,y,0))
  return [p.x,-p.z]
 })]),
 ['track entrance',[[-472.5,-1101.6],[-451,-1101.6]]],
 ['pavilion and both shores',crossing],
 ['west bank',[[-600.9,-1158.6],[-602.22,-1156.83]]],
 ['cafe steps',[[-558.7,-1097.35],[-558.7,-1084.2]]],
 ['south bleachers',[[-411,-1203],[-411,-1191]]],
 ['grandstand stairs',[[-366.6,-1127.68],[-358,-1127.68]]],
 ['grove stairs',[-10.23,-2.35].map(t=>[-612-t*Math.sin(.55),-1169+t*Math.cos(.55)])]
]
const outcomes=checks.flatMap(([name,path])=>[walk(name,path),walk(name,path,true)])
if(verbose)console.table(tests)
assert.ok(outcomes.every(Boolean),'blocked walking path')
console.log(tests.length+' bidirectional traversals checked, including the C4 gate, raised decks and all stair flights')

// An elevated tripod should ease down, even at 30 Hz. Slopes and a long
// downward gaze must not change the direction of a freestanding walker.
const xyz=new T.Vector3(-452,0,1157),zero=new T.Vector3()
for(const fps of [30,60,165]){
 feet.reset()
 const eye=xyz.clone(),level=ground(eye.x,eye.z)
 eye.y=level+3.45
 const gaze=new T.Vector3(-3,-14,7),look=eye.clone().add(gaze)
 let last=eye.y
 for(let i=0;i<fps*2;i++){
  feet.move(eye,look,zero,1/fps)
  assert.ok(last-eye.y<.2&&eye.y-level>1.54,'abrupt entrance')
  last=eye.y
 }
 assert.ok(Math.abs(eye.y-level-eyeHeight)<.001&&!feet.settling)
 assert.ok(look.sub(eye).distanceTo(gaze)<.0001)
}
for(const s of [0,17.8,125,345,372.4,542,649,length]){
 const [x,y]=sample(s)
 assert.ok(Math.abs(nearest(x,y)-s)<.005,'manual route recovery')
}
assert.ok(!Number.isFinite(ground(-567.85,1158.15)),'pond must not be walkable')
{
 feet.reset()
 const eye=new T.Vector3(-600.9,17.7,1158.6),origin=eye.clone()
 const forward=new T.Vector3(.8,0,-.596).normalize()
 const target=eye.clone().addScaledVector(forward,16)
 // A large, fast input must stop at the shore rather than crossing it.
 for(let i=0;i<30;i++)feet.move(eye,target,forward.clone().multiplyScalar(.226),.0625)
 assert.ok(eye.distanceTo(origin)<.86&&Number.isFinite(feet.sample(eye.x,eye.z)))
}
// Run toward the parked vehicles with a long step. The walker must
// stop at the body panel rather than clipping into either side.
for(const side of [-1,1])for(const slope of [0,.154,-.2]){
 feet.reset()
 const eye=new T.Vector3(-739.98,0,1131.71)
 eye.y=ground(eye.x,eye.z)+eyeHeight
 const target=eye.clone().add(new T.Vector3(9*side,-8,0))
 const d=new T.Vector3(.314*side,0,.314*slope)
 for(let j=0;j<18;j++)feet.move(eye,target,d,1/14)
 const advance=(eye.x+739.98)*side
 assert.ok(advance>.85&&advance<1.9,'parked vehicle clearance '+side+' '+advance)
}
for(const [x,y] of [[11.39,-11.03],[20,-14.4],[-4,-25.1],[29,-24.1],[28.5,-15],[26.29,-28.25]]){
 const p=world(new T.Vector3(x,y,0))
 assert.ok(!Number.isFinite(feet.sample(p.x,p.z)),'courtyard barriers')
}
for(let j=0;j<5;j++){
 const [x,y,z]=court.pose(j,1.6)
 const h=feet.sample(x,z)
 assert.ok(Number.isFinite(h)&&y-h>1.48,'C4 viewpoint '+(j+1)+' has no clearance')
}
for(const [x,y,offset] of [[0,-19,.079],[-18,-20,.106],[11,-14,.106],[26,-17,.079]]){
 const p=world(new T.Vector3(x,y,meta.grade[30+y][30+x]+offset))
 assert.ok(Math.abs(court.ground(p.x,p.z)-p.y)<.012,'C4 mesh height '+[x,y])
}
console.log('Checked photo-to-walk easing, blocked water, shelter bounds and playback return')
if(process.argv.includes('--stress'))(await import('./walk-stress.mjs')).stress(feet)
