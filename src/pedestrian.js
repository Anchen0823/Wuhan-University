import {MathUtils,Vector3} from 'three'
import {inverse} from './c4/frame.js'
import {pass} from './c4/walk.js'

export const eyeHeight=1.68
// Just above the 319 mm side terrace and below a double step.
const maxStep=.33,maxDrop=.33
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
  // At a very short corner two legal risers can still exceed the vertical
  // range of one stride. Slow the crossing until the weight transfer can
  // finish without a camera jump. This also works while reversing.
  const maxRise=1.36*dt
  const duration=Math.min(.98,.19+Math.sqrt(entry)*.36)
  const entering=entry>0&&elapsed<duration
  let brace=0
  const n=Math.max(1,Math.ceil(delta.length()/.067))
  const dx=delta.x/n,dz=delta.z/n
  function advance(x,z){
   if(!x&&!z)return false
   const h=sample(eye.x+x,eye.z+z)
   if(!Number.isFinite(h)||h-feet>maxStep||feet-h>maxDrop)return false
   const required=h+eyeHeight-eye.y
   if(!reduce&&!entering&&Math.abs(required)>.165+maxRise){
    brace=Math.sign(required)
    return false
   }
   eye.x+=x;eye.z+=z;feet=h
   return true
  }
  for(let i=0;i<n;i++){
   if(advance(dx,dz))continue
   if(brace)break
   // Slide parallel to walls instead of stopping at oblique approaches.
   if(Math.abs(dx)>Math.abs(dz)){if(!advance(dx,0))advance(0,dz)}
   else if(!advance(0,dz))advance(dx,0)
  }
  const travel=Math.hypot(eye.x+shift.x,eye.z+shift.z)
  gait=(gait+travel*Math.PI/.775)%(2*Math.PI)
  weight=reduce?0:MathUtils.damp(weight,Math.min(1,travel/Math.max(.001,dt*1.38)),13,dt)
  elapsed+=dt
  const lift=entry*(1-MathUtils.smootherstep(elapsed,0,duration))
  const rest=feet+eyeHeight+lift
  // Shift weight from one foot to the other over a stride. Compensate
  // for the delay of the exponential damper in metres, so the head starts
  // rising before a step at both low and high refresh rates. The actual
  // collision capsule stays at the current contact, never at a predicted one.
  const stiffness=19
  let slope=0
  if(!reduce&&travel>.0001&&dt>0){
   const lead=Math.min(.221,travel/Math.expm1(stiffness*dt))
   let sum=0,norm=0
   for(let i=-5;i<=5;i++){
    const t=(lead+i*.079)/travel
    const level=sample(eye.x+(eye.x+shift.x)*t,eye.z+(eye.z+shift.z)*t)
    const rise=level-feet
    if(!Number.isFinite(rise)||rise>maxStep||rise< -maxDrop)continue
    const k=1-.016*i*i
    sum+=k*rise
    norm+=k
   }
   slope=norm?sum/norm*Math.min(1,travel/(.84*dt)):0
  }
  const goal=rest+slope+Math.sin(2*gait)*.016*weight
  const damped=MathUtils.damp(eye.y,goal,stiffness,dt)
  const amount=brace?brace*maxRise:MathUtils.clamp(damped-eye.y,-maxRise,maxRise)
  eye.y=reduce?rest:MathUtils.clamp(entering?damped:eye.y+amount,rest-.166,rest+.169)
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
