// Reproducible, independent of browser frame pacing. Exercise fast, diagonal
// and reverse steps with a steep downward gaze at actual exported locations.
import {Vector3} from 'three'
import assert from 'node:assert/strict'
import {eyeHeight} from '../src/pedestrian.js'

export function stress(feet){
 const starts=[
  ['C4',-974.607,1162.218],['gate',-970.83,1157.63],['laboratory',-939.3,1119.96],
  ['curve',-949.2,1116.61],['ascent',-897.2,1089.55],['steps',-754.58,1149.25],
  ['descent',-747.33,1149.07],['parking',-740.04,1124.33],['bridge',-579.61,1153.99],
  ['street',-612.31,1102.99],['terrace',-558.67,1096.31],['grove',-603.60,1180.30],
  ['stones',-601.4,1121.7],['track',-383,1111],['stand',-366.6,1127.68],
  ['west track',-472.5,1101.6],['west bank',-600.9,1158.6]
 ]
 let count=0,low=10,high=0,maxDelta=0,total=0,stops=0
 const worst={}
 const step=new Vector3(),gaze=new Vector3(),eye=new Vector3(),target=new Vector3()
 for(const [name,x,z] of starts){
  const start=feet.sample(x,z)
  assert.ok(Number.isFinite(start),'inaccessible seed '+name)
  let moved=0
  for(const fps of [16,30,75,165])for(let i=0;i<16;i++){
   feet.reset()
   eye.set(x,start+eyeHeight,z)
   let angle=(i+.231)*Math.PI/8
   const dt=1/fps,speed=i%3===1?1.54:3.62
   const n=Math.ceil(4.3*fps)
   for(let j=0;j<n;j++){
    angle+=dt*.62*Math.sin(1.48*j*dt+i)
    const dx=Math.cos(angle),dz=Math.sin(angle)
    gaze.set(dx,(i%2?1:-1)*9.74,dz)
    target.copy(eye).add(gaze)
    const e=eye.x,b=eye.y,u=eye.z
    const d=j/n<.7?speed:j/n<.88?-speed*.78:0
    step.set(dx*d*dt,0,dz*d*dt)
    feet.move(eye,target,step,dt)
    const h=feet.sample(eye.x,eye.z),clearance=eye.y-h
    if(!(clearance>=1.49&&clearance<=1.87))
     throw Error(name+' '+fps+' Hz, '+i+'/'+j+', clearance='+clearance+' at '+eye.toArray())
    assert.ok(target.sub(eye).distanceToSquared(gaze)<1e-12,name+' changed pitch')
    const travelled=Math.hypot(eye.x-e,eye.z-u)
    assert.ok(travelled<1e-7+Math.abs(d*dt),name+' excessive speed')
    moved+=travelled
    if(d>0&&travelled<.001)stops++
    low=Math.min(low,clearance);high=Math.max(high,clearance)
    const jump=Math.abs(eye.y-b)
    assert.ok(jump<1.361*dt,name+' vertical speed '+jump*fps)
    if(jump>(worst[fps]?.jump||0))worst[fps]={jump,name,i,j,from:[e,b,u,feet.sample(e,u)],to:[...eye.toArray(),h]}
    maxDelta=Math.max(maxDelta,jump)
    count++
   }
   assert.ok(!feet.settling||Math.abs(eye.y-feet.sample(eye.x,eye.z)-eyeHeight)<.002,'no rest at '+name)
  }
  assert.ok(moved>16,'trapped at '+name)
  total+=moved
 }
 if(process.argv.includes('--jumps'))console.log(worst)
 const peaks=Object.fromEntries(Object.entries(worst).map(([fps,row])=>[fps,row.jump]))
 console.log('Walking stress',JSON.stringify({seeds:starts.length,count,low,high,maxDelta,peaks,total,stops}))
}
