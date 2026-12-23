import * as T from 'three'
import {local,world} from './frame.js'

const {clamp,radToDeg}=T.MathUtils
// Local clearance envelope for the baked shelters and courtyard entrances.
export function pass(a,b){
 if(a>=28.89&&a<30.15&&b> -20.85&&b< -16.63)return true
 if(a< -28.72||a>28.89||b< -28.61||b> -10.39)return false
 if(b> -15.96&&b< -11.28&&((a>-27.93&&a< -20.19)||(a> -15.1&&a<8.11)||(a>15.6&&a<23.55)))return false
 if(b< -22.95&&b> -26.78&&a> -15.1&&a<6.74)return false
 if(b< -26.79&&((a>14.25&&a<24.88)||(a< -23.5&&a> -25.6)))return false
 if(b< -28.17&&a>=24.88&&a<27.36)return false
 if(b> -16.65&&a>27.18)return false
 if(a< -23.6&&a> -25.9&&b< -24.85&&b> -26.96)return false
 if((Math.abs(a-11.39)<2.1||Math.abs(a+17.84)<2.1)&&(b> -11.3||b< -27.79))return false
 return true
}

// The grade grid describes the subgrade. Index the actual decoded paving,
// including the raised paths to the doors and the two inspection covers.
function apron({position:p,indices:ix}){
 const cells=new Map(),cell=(i,j)=>i+64*j
 for(let k=0;k<ix.length;k+=3){
  const a=ix[k]*3,b=ix[k+1]*3,c=ix[k+2]*3
  const x=p[a],y=p[a+1],z=p[a+2]
  const u=p[b]-x,v=p[b+1]-y,w=p[b+2]-z
  const s=p[c]-x,t=p[c+1]-y,r=p[c+2]-z
  const det=u*t-v*s
  if(det<1e-6||Math.hypot(v*r-w*t,w*s-u*r)>det*.55)continue
  const record={x,y,z,u:u/det,v:v/det,s:s/det,t:t/det,w,r}
  for(let i=Math.floor(Math.min(x,p[b],p[c])/2);i<=Math.max(x,p[b],p[c])/2;i++)
   for(let j=Math.floor(Math.min(y,p[b+1],p[c+1])/2);j<=Math.max(y,p[b+1],p[c+1])/2;j++){
    const key=cell(i,j)
    if(!cells.has(key))cells.set(key,[])
    cells.get(key).push(record)
   }
 }
 return (x,y)=>{
  let h=-Infinity
  const candidates=cells.get(cell(Math.floor(x/2),Math.floor(y/2)))
  if(candidates)for(const a of candidates){
   const dx=x-a.x,dy=y-a.y
   const u=dx*a.t-dy*a.s,v=dy*a.u-dx*a.v
   if(u>=-1e-5&&v>=-1e-5&&u+v<=1.00001)h=Math.max(h,a.z+a.w*u+a.r*v)
  }
  return h
 }
}

export function walker({grade:grid,camera},mesh){
 const paving=apron(mesh)
 function terrain(x,y){
   const u=clamp(x+30,0,59.999),v=clamp(y+30,0,19.999)
   const i=Math.floor(u),j=Math.floor(v)
   const row=j=>grid[j][i]*(1-u+i)+grid[j][i+1]*(u-i)
   return row(j)*(1-v+j)+row(j+1)*(v-j)
 }
 function ground(x,z){
  const p=local(new T.Vector3(x,0,z))
  p.z=paving(p.x,p.y)
  if(!Number.isFinite(p.z))p.z=terrain(p.x,p.y)+.079
  return world(p).y
 }
 function pose(index,aspect){
  // Frame the window study from the pavement, not the aerial still camera.
  const windowEye=paving(7,-16.56)+1.68
  const [x,y,z,yaw,pitch,fov]=index===4
   ?[26.43,-16.79,paving(26.43,-16.79)+1.68,Math.atan2(-12.68,3.31),.143,.868]
   :index===3
   ?[7,-16.56,windowEye,Math.atan2(6.82,-5.217),Math.atan2(5.83-windowEye,8.59),.69]
   :camera[['01','08','05'][index]]
  const eye=new T.Vector3(x,y,z)
  const target=eye.clone().addScaledVector(new T.Vector3(Math.cos(yaw)*Math.cos(pitch),
   Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch)),16)
  return [...world(eye).toArray(),...world(target).toArray(),
   Math.min(93,radToDeg(fov)*Math.max(1,1.24/aspect)**.687)]
 }
 return {ground,pose}
}
