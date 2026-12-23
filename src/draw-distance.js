import * as T from 'three'

// Layer 0 is the player, 1 is the reflected lake. Only disable layers,
// keeping the geometry available for collision queries and map returns.
const centre=new T.Vector3(-577,16,1148)
export function visibility(scene,lite){
 const chunks=[]
 let last=new T.Vector3(1e6,0,0),was
 function add(mesh,range=0,local=false){
  const type=mesh.material.name
  if(mesh.name==='星湖水面'||type==='Pond')return
  if(mesh.isInstancedMesh&&!mesh.boundingBox)mesh.computeBoundingBox()
  if(!mesh.geometry.boundingBox)mesh.geometry.computeBoundingBox()
  const box=(mesh.isInstancedMesh?mesh.boundingBox:mesh.geometry.boundingBox).clone().applyMatrix4(mesh.matrixWorld)
  const dist=box.distanceToPoint(centre)
  const detail=type==='Foliage'||type==='Metalwork'||type==='Timber'||type==='Paint'||type==='SnowCap'
  if(!local&&dist<(detail?119:188)&&!mesh.name.includes('停车场'))mesh.layers.enable(1)
  if(!range)range=detail?222:449
  if(box.max.y>37)range=Math.max(range,594)
  if(type==='Relief'||type==='Lake')return
  chunks.push({mesh,box,local,range:range*(lite ? .83 : 1)})
  was=undefined
 }
 function lights(){
  scene.traverse(o=>{if(o.isLight||o.isPoints)o.layers.enable(1)})
 }
 function update(eye,onFoot){
  if(onFoot===was&&last.distanceToSquared(eye)<4)return
  was=onFoot
  last.copy(eye)
  for(const {mesh,box,range,local} of chunks){
   const visible=(!onFoot&&!local)||box.distanceToPoint(eye)<=range
   if(visible)mesh.layers.enable(0)
   else mesh.layers.disable(0)
  }
 }
 return {add,lights,update}
}
