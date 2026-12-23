import * as T from 'three'
import {bones} from './figure.js'

const {sin,cos,PI,abs,min,max,sqrt}=Math,turn=2*PI
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z)
const forward=V(0,0,-1)
const frac=n=>n-Math.floor(n)
const blend=(a,b,t)=>a+(b-a)*t
const smooth=t=>t*t*(3-2*t)

// Distances are measured on the centre of the lane. All four joins
// share the tangent of the straight with the adjoining semicircle.
export function track(radius,distance){
 const length=84.39,bend=PI*radius,half=length+bend
 const s=frac(distance/(2*half))*2*half
 const sign=s<half?1:-1,u=s<half?s:s-half
 const a=max(0,(u-length)/radius)
 return {x:sign*radius*cos(a),z:sign*(u<length?length*.5-u:-length*.5-radius*sin(a)),
  yaw:a+(sign===1?0:PI)}
}
function frame(p,pitch=0,yaw=0,roll=0){
 return new T.Matrix4().makeRotationFromEuler(new T.Euler(pitch,yaw,roll,'YXZ')).setPosition(p)
}
function joint(a,b,rest,previous){
 const y=a.clone().sub(b)
 const length=y.length()
 y.normalize()
 const x=V(1,0,0)
 if(previous){
  // Parallel transport the upper joint frame along the limb so the
  // forearm cannot abruptly roll when it passes through horizontal.
  const axis=V().setFromMatrixColumn(previous,1).normalize()
  x.setFromMatrixColumn(previous,0).applyQuaternion(new T.Quaternion().setFromUnitVectors(axis,y))
 }else{
  if(abs(y.x)>.987)x.set(0,0,-1)
  x.addScaledVector(y,-x.dot(y)).normalize()
 }
 const z=x.clone().cross(y)
 return new T.Matrix4().makeBasis(x,y.multiplyScalar(length/rest),z).setPosition(a)
}
// Two links with a preferred bend plane in torso-local coordinates.
// Clamp the target to the reach sphere to keep both lengths constant.
function solve(a,b,direction,l0,l1){
 const axis=b.clone().sub(a)
 const d=T.MathUtils.clamp(axis.length(),abs(l0-l1)+.001,l0+l1-.001)
 axis.normalize()
 b.copy(a).addScaledVector(axis,d)
 const along=(l0*l0-l1*l1+d*d)/(2*d)
 const out=sqrt(max(0,l0*l0-along*along))
 direction.addScaledVector(axis,-direction.dot(axis)).normalize()
 return a.clone().addScaledVector(axis,along).addScaledVector(direction,out)
}
function sample(x,steps){
 for(let i=1;i<steps.length;i++){
  const [a,u]=steps[i-1],[b,v]=steps[i]
  if(x<=b)return blend(u,v,smooth((x-a)/(b-a)))
 }
 return steps.at(-1)[1]
}
// During stance the heel moves backwards relative to the pelvis at
// precisely the athlete's forward speed. Roll first about the heel,
// then about the ball of the foot, before starting the recovery swing.
export function ankle(phase,span){
 const t=frac(phase)
 const tilt=sample(t,[[0,.146],[.074,0],[.202,0],[.31,-.52],[.47,-1.047],[.61,-.742],[.84,.031],[.934,.207],[1,.146]])
 const pivot=tilt>=0?.079:-.047-.126*cos(PI/7)
 const swing=t<.31?0:sample(t,[[.31,0],[.497,.271],[.603,.238],[.792,.094],[.935,.041],[1,0]])
 const z=t<.31?(t-.15)*span:sample(t,[[.31,.16],[.445,.246],[.59,.191],[.765,-.068],[.91,-.192],[1,-.15]])*span
 return {y:.09*cos(tilt)+pivot*sin(tilt)+swing,z:z+.09*sin(tilt)+pivot*(1-cos(tilt)),tilt}
}
export function athletePose(actor,time){
 const {kind}=actor,run=kind==='run',dribble=kind==='ball',guard=kind==='defend'
 const t=time+actor.phase
 const phase=frac(t/actor.period)
 const lean=actor.lean||0
 const a=phase*turn
 const sway=run?.011*sin(a):.027*cos(a)
 const base=run?.873-.031*cos(2*(a-.913)):guard?.766:dribble?.818:kind==='snow'?.896-.082*lean:.915
 const height=base+(run?0:(guard||dribble?.024:.008)*sin(a))
 const hip=V(sway,height,0)
 const pitch=run?-.178+.026*sin(a*2):guard?-.296:dribble?-.283:-.062-.38*lean+.017*cos(a)
 const twist=run?.15*cos(a+.55):.071*sin(a)
 const result=new Array(bones)
 result[0]=frame(hip,pitch,twist,sway*.52)
 result[1]=frame(V(0,.549,-.029).applyMatrix4(result[0]),pitch*.285,
                 run?.12*sin(t*.42):.245*sin(a*.55),-.021*sin(a))
 result[2]=frame(hip,0,-twist*.52,-sway*.67)
 for(const side of [-1,1]){
  const k=side<0?3:9
  const offset=frac(phase+(side>0?.5:0))
  const seat=V(side*.093,0,0).applyMatrix4(result[2])
  const support=run?ankle(offset,actor.period*actor.speed/actor.size):
    {y:.09,z:side*(guard?.12:dribble?.226:actor.step),tilt:0}
  const foot=V(side*(run?.07:guard?.346:dribble?.245:.143),support.y,support.z)
  const knee=solve(seat,foot,forward.clone().setX(side*(run?.067:guard?.483:.19)),.437,.433)
  result[k]=joint(seat,knee,.437)
  result[k+1]=joint(knee,foot,.433,result[k])
  result[k+2]=frame(foot,support.tilt,-side*(run?.048:.161))
  const shoulder=V(side*.187,.413,0).applyMatrix4(result[0])
  let end,elbow
  if(run){
   const upper=.11+.762*cos(turn*offset+.617)
   elbow=shoulder.clone().add(V(.048*side,-.297*cos(upper),.297*sin(upper)))
   const angle=upper-1.534-.146*sin(turn*offset)
   end=elbow.clone().add(V(-.044*side,-.251*cos(angle),.251*sin(angle)))
  }else{
   // Guards stay low with the elbows out. The wrist of a dribbler
   // follows the upper portion of a ballistic bounce.
   end=V(side*(.239+.04*lean),height-.042+.191*lean,-.16-.514*lean)
   if(guard)end=V(side*(.507+.051*sin(a)),height+.402-.124*side+.083*cos(a)*side,-.309-.053*sin(a))
   else if(dribble&&side>0)end=V(.368,height+.21-.113*cos(a),-.421)
   else if(actor.chat&&side<0)end=V(-.147,height+.252+.046*cos(a),-.38)
   else if(kind==='snow'&&lean<.4)end=V(side*.209,height+.066,-.122)
   elbow=solve(shoulder,end,V(.31*side,-.46,1),.301,.257)
  }
  result[k+3]=joint(shoulder,elbow,.301)
  result[k+4]=joint(elbow,end,.257,result[k+3])
  result[k+5]=joint(end,end.clone().addScaledVector(end.clone().sub(elbow).normalize(),.1),.1,result[k+4])
 }
 if(dribble){
  const u=frac(phase)
  const ballY=.122+4*u*(1-u)*(.897+.026*sin(a))
  actor.ball=V(.391,ballY,-.47)
 }
 return result
}
