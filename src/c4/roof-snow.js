import * as T from 'three'
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'

// The east return runs in the other direction. Fit all five caps to the
// actual panes in each LOD. The very same bounds shelter the ground.
export function shelterSnow(panes){
 const bounds=Array.from({length:5},()=>new T.Box3())
 for(let j=0;j<panes.length;j+=3){
  const p=new T.Vector3().fromArray(panes,j)
  if(p.z<2||p.z>4)continue
  const sector=p.x>26?4:p.y< -20?3:p.x< -18?0:p.x<12?1:2
  bounds[sector].expandByPoint(p)
 }
 const eaves=[],shells=[]
 for(const b of bounds){
  if(b.isEmpty())throw Error('Missing glazed bay')
  const c=b.getCenter(new T.Vector3()),size=b.getSize(new T.Vector3())
  const w=size.x+.189,d=size.y+.185
  const z=b.max.z+.095
  const shell=new RoundedBoxGeometry(w,d,.086,2,.033)
  shell.translate(c.x,c.y,z)
  shell.deleteAttribute('uv')
  shell.deleteAttribute('normal')
  const pos=shell.attributes.position
  const paint=new Uint8Array(pos.count*3).fill(255)
  const light=new Uint8Array(pos.count*2).fill(255)
  shell.setAttribute('pigment',new T.BufferAttribute(paint,3,true))
  shell.setAttribute('visibility',new T.BufferAttribute(light,2,true))
  eaves.push(new T.Vector4(c.x,c.y,w/2,d/2))
  shells.push(shell)
 }
 const geometry=mergeGeometries(shells)
 for(const g of shells)g.dispose()
 return {geometry,eaves}
}
