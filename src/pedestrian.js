import {MathUtils,Vector3} from 'three'
import {inverse} from './c4/frame.js'
import {pass} from './c4/walk.js'

export const eyeHeight=1.68
const maxStep=.351,maxDrop=.39
const localPoint=new Vector3()

// All motion is applied to the feet. The sight line is a direction, so a
// pitch change, a long lens or a target on another hill cannot lift the feet.
export function pedestrian(map,court,enterRoad,reduce=false){
 let gait=0,weight=0,feet,settling=false,entry=0,elapsed=0
 const shift=new Vector3()
 function sample(x,z,solid=true){
  if(x< -1799||x>1439||z< -2249||z>1589)return NaN
  const yard=court()
  if(yard&&x< -965&&x> -1031&&z>1147&&z<1172){
   const p=localPoint.set(x,0,z).applyMatrix4(inverse)
   if(p.x>=-29.65&&p.x<=30&&p.y> -29.38&&p.y< -9.68){
    if(solid&&!pass(p.x,p.y))return NaN
    const h=yard.ground(x,z)
    // Merge the two independently baked aprons over the last metre.
    if(p.x>28.9&&map())return MathUtils.lerp(h,map().floorAt(x,z),MathUtils.smoothstep(p.x,28.9,30))
    return h
   }
  }
  const index=map()
  if(!index)return NaN
  const height=index.floorAt(x,z)
  return solid&&index.blocked(x,z,height)?NaN:height
 }
 function reset(){
  feet=undefined;weight=0;gait=0;settling=false;entry=elapsed=0
 }
 function move(eye,target,delta,dt){
  shift.copy(eye).negate()
  if(feet===undefined){
   feet=sample(eye.x,eye.z,false)
   if(!Number.isFinite(feet)){reset();return false}
   // Retain photographic viewpoints while stationary. Ease down from a
   // higher tripod when walking starts without changing the viewing angle.
   entry=reduce?0:Math.max(0,eye.y-feet-eyeHeight-.12)
  }
  const n=Math.max(1,Math.ceil(delta.length()/.067))
  const dx=delta.x/n,dz=delta.z/n
  function advance(x,z){
   if(!x&&!z)return false
   const h=sample(eye.x+x,eye.z+z)
   if(!Number.isFinite(h)||h-feet>maxStep||feet-h>maxDrop)return false
   eye.x+=x;eye.z+=z;feet=h
   return true
  }
  for(let i=0;i<n;i++){
   if(advance(dx,dz))continue
   // Slide parallel to walls instead of stopping at oblique approaches.
   if(Math.abs(dx)>Math.abs(dz)){if(!advance(dx,0))advance(0,dz)}
   else if(!advance(0,dz))advance(dx,0)
  }
  const travel=Math.hypot(eye.x+shift.x,eye.z+shift.z)
  gait=(gait+travel*Math.PI/.775)%(2*Math.PI)
  weight=reduce?0:MathUtils.damp(weight,Math.min(1,travel/Math.max(.001,dt*1.38)),13,dt)
  elapsed+=dt
  const lift=entry*(1-MathUtils.smootherstep(elapsed,0,Math.min(.98,.19+Math.sqrt(entry)*.36)))
  const rest=feet+eyeHeight+lift
  // Bounded suspension on risers, a small footfall on flat ground, no roll.
  const goal=rest+Math.sin(2*gait)*.016*weight
  eye.y=reduce?rest:MathUtils.clamp(MathUtils.damp(eye.y,goal,19,dt),rest-.123,rest+.165)
  settling=lift>.0001||weight>.002||Math.abs(eye.y-rest)>.0004
  if(!settling)eye.y=rest
  shift.add(eye)
  target.add(shift)
  if(travel&&eye.x> -972&&eye.x< -967){
   const p=localPoint.copy(eye).applyMatrix4(inverse)
   if(p.x>28.72&&p.y> -20.85&&p.y< -16.63&&shift.x>0)enterRoad()
  }
  return shift.lengthSq()>1e-15
 }
 return {reset,move,sample,get settling(){return settling}}
}
