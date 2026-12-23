// Headless kinematics checks against the exact meshes and motions used
// in the client. No browser, photo set, display adapter or Blender needed.
import assert from 'node:assert/strict'
import * as T from 'three'
import {athletePose,track} from '../src/people/stride.js'
import {figure,bones,colours} from '../src/people/figure.js'
import {session,locate} from '../src/people/session.js'

const v=new T.Vector3(),q=new T.Vector3(),c=new T.Vector3()
let min=Infinity,max=-Infinity,planted=0,samples=0,passes=Infinity
const figures=new Map()
function soles(winter,near,style){
 const key=[winter,near,style].join('/')
 if(figures.has(key))return figures.get(key)
 const {attributes:{position,tag,normal}}=figure(winter,near,style)
 const points=[]
 for(let i=0;i<position.count;i++){
  const joint=tag.getX(i)
  assert(joint>=0&&joint<bones&&Number.isInteger(joint))
  assert(tag.getY(i)>=0&&tag.getY(i)<colours)
  assert(Number.isFinite(q.fromBufferAttribute(normal,i).length()))
  if(joint===5||joint===11)points.push([joint,new T.Vector3().fromBufferAttribute(position,i)])
 }
 assert(points.length>100)
 figures.set(key,points)
 return points
}
function position(m,out){return out.setFromMatrixPosition(m)}
function loop(a){
 const r=a.radius,straight=84.39,half=straight+Math.PI*r
 for(const s of [0,straight,half,half+straight,2*half]){
  const p=track(r,s)
  for(const delta of [-.0001,.0001]){
   const near=track(r,s+delta)
   assert(Math.abs((near.x-p.x)/delta+Math.sin(p.yaw))<.00001)
   assert(Math.abs((near.z-p.z)/delta+Math.cos(p.yaw))<.00001)
  }
 }
 for(let i=0;i<256;i++){
  const s=2*half*i/256
  const p=track(r,s),end=track(r,s+2*half)
  assert(Math.abs(Math.hypot(p.x,Math.max(0,Math.abs(p.z)-straight/2))-r)<1e-9)
  assert(Math.hypot(p.x-end.x,p.z-end.z)<1e-9)
 }
 for(const s of [24,straight+1.3*r]){
  const p=track(r,s),viewer=new T.Vector3(p.x,1.68,p.z)
  for(let i=-100;i<=100;i++){
   locate(a,(s-a.distance+i*.03)/a.speed,c,viewer)
   const xz=position(a.matrix,v)
   passes=Math.min(passes,Math.hypot(xz.x-p.x,xz.z-p.z))
  }
 }
}
function test(a,winter){
 assert.equal(a.kit.length,colours)
 const run=a.kind==='run'
 if(run)loop(a)
 const tiers=[soles(winter,true,a.style),soles(winter,false,a.style%2)]
 let bounce=Infinity
 for(let i=0;i<144;i++){
  const t=i/144*a.period-a.phase
  const pose=athletePose(a,t)
  assert(pose.length===bones&&pose.every(m=>m.elements.every(Number.isFinite)))
  for(const j of [3,9])for(let n=0;n<2;n++){
   const size=position(pose[j+n],v).distanceTo(position(pose[j+n+1],q))
   assert(Math.abs(size-(n?.433:.437))<1e-5)
  }
  if(a.kind==='ball'){
   assert(a.ball.y>=.122-1e-7&&a.ball.y<=1.04)
   const palm=v.set(0,-.05,0).applyMatrix4(pose[14])
   bounce=Math.min(bounce,palm.distanceTo(a.ball))
  }
  for(const points of tiers){
   let y=Infinity
   for(const [joint,p] of points)y=Math.min(y,v.copy(p).applyMatrix4(pose[joint]).y*a.size)
   min=Math.min(min,y)
   max=Math.max(max,y)
   if(!run||i%72/144<.31)planted=Math.max(planted,y)
   samples++
  }
 }
 if(a.kind==='ball')assert(bounce>=.124&&bounce<.157)
}
for(const winter of [false,true]){
 const actors=session(winter)
 assert(actors.length>=42)
 for(const actor of actors)test(actor,winter)
}
console.log('Athletics', {samples,min,max,planted,passes})
assert(min>-.00001&&planted<.0001&&max>.036&&max<.081)
assert(passes>.63)
