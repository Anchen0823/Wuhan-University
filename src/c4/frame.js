import * as T from 'three'
import frames from '../frames.json' with {type:'json'}

// Blender's local east/north/up frame to the existing Three.js campus.
// Do not align by eye. views.json, west-route.json and the GLBs share this datum.
const [x,y,z,angle]=frames.c4,c=Math.cos(angle),s=Math.sin(angle)
export const placement=new T.Matrix4().set(
 c,-s,0,x,
 0,0,1,z,
 -s,-c,0,-y,
 0,0,0,1
)
export const inverse=placement.clone().invert()
export const local=p=>p.clone().applyMatrix4(inverse)
export const world=p=>p.clone().applyMatrix4(placement)
const centre=world(new T.Vector3(0,-19.5,6))
export const distanceToCourt=p=>centre.distanceTo(p)
export const courtyard=p=>{
 const v=local(p)
 return Math.abs(v.x)<29.65&&v.y> -29.38&&v.y< -9.68&&v.z>0&&v.z<12
}
export const baseDorm=name=>/^国软.*(C4|19舍|20舍)|^(19|20)(舍)?(\.?\d{3})?$/.test(name)
