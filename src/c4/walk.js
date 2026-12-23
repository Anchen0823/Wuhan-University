import * as T from 'three'
import {local,world} from './frame.js'

const {clamp,radToDeg}=T.MathUtils
// Solid objects in the court, in metres. Slide along the free axis when
// meeting an obstacle and substep long drags so they cannot cross a shelter.
function pass(a,b){
 if(a< -28.72||a>28.89||b< -28.61||b> -10.39)return false
 if(b> -15.96&&b< -11.28&&((a>-27.93&&a< -20.19)||(a> -15.1&&a<8.11)||(a>15.6&&a<28.22)))return false
 if(b< -22.95&&b> -26.78&&a> -15.1&&a<6.74)return false
 if(b< -26.79&&((a>14.25&&a<23.08)||(a< -23.5&&a> -25.6)))return false
 if(b> -12.43&&a>27.32)return false
 if(a< -23.6&&a> -25.9&&b< -24.85&&b> -26.96)return false
 if((Math.abs(a-11.39)<2.1||Math.abs(a+17.84)<2.1)&&(b> -11.3||b< -27.79))return false
 return true
}

export function walker({grade:grid,camera}){
 function terrain(x,y){
   const u=clamp(x+30,0,59.999),v=clamp(y+30,0,19.999)
   const i=Math.floor(u),j=Math.floor(v)
   const row=j=>grid[j][i]*(1-u+i)+grid[j][i+1]*(u-i)
   return row(j)*(1-v+j)+row(j+1)*(v-j)
 }
 function ground(x,z){
  const p=local(new T.Vector3(x,0,z))
  p.z=terrain(p.x,p.y)
  return world(p).y
 }
 function move(eye,target,delta,exit){
  const p=local(eye),end=local(eye.clone().add(delta))
  const n=Math.max(1,Math.ceil(delta.length()/.105)),dx=(end.x-p.x)/n,dy=(end.y-p.y)/n
  const height=clamp(p.z-terrain(p.x,p.y),1.48,2.03)
  for(let i=0;i<n;i++){
   if(p.x+dx>28.89&&p.y> -20.85&&p.y< -16.63){
    exit()
    return
   }
   if(pass(p.x+dx,p.y))p.x+=dx
   if(pass(p.x,p.y+dy))p.y+=dy
  }
  p.z=terrain(p.x,p.y)+height
  const next=world(p)
  target.add(next.clone().sub(eye))
  eye.copy(next)
 }
 function pose(index,aspect){
  // Frame the window study from the pavement, not the aerial still camera.
  const windowEye=terrain(7,-16.56)+1.76
  const [x,y,z,yaw,pitch,fov]=index===3
   ?[7,-16.56,windowEye,Math.atan2(6.82,-5.217),Math.atan2(5.83-windowEye,8.59),.69]
   :camera[['01','08','05'][index]]
  const eye=new T.Vector3(x,y,z)
  const target=eye.clone().addScaledVector(new T.Vector3(Math.cos(yaw)*Math.cos(pitch),
   Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch)),16)
  return [...world(eye).toArray(),...world(target).toArray(),
   Math.min(93,radToDeg(fov)*Math.max(1,1.24/aspect)**.687)]
 }
 return {ground,move,pose}
}
