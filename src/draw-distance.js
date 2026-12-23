import * as T from 'three'

// Layers: 0 for the player, 1 for the lake and 2 for the wet street.
// Keep geometry available for collision queries and map returns.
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
  const street=mesh.name.startsWith('星湖路')
  const crowns=mesh.isInstancedMesh&&box.min.x< -486&&box.max.x> -643&&box.min.z<1121&&box.max.z>1066
  if((street||crowns)&&type!=='Bitumen'&&type!=='Paving'&&type!=='Marking'&&type!=='Drain')mesh.layers.enable(2)
  const detail=type==='Foliage'||type==='Metalwork'||type==='Timber'||type==='Paint'||type==='SnowCap'
  const proxy=type==='PlantHull'
  const skyline=!street||type==='Cladding'||type==='SignLit'||type==='WindowLight'||type.startsWith('Lettering')
  if(!local&&!proxy&&skyline&&dist<(detail?119:188)&&!mesh.name.includes('停车'))mesh.layers.enable(1)
  if(proxy)range=105
  if(!range)range=detail?222:449
  if(box.max.y>37)range=Math.max(range,594)
  if(type==='Relief'||type==='Lake')return
  chunks.push({mesh,box,local,proxy,range:range*(lite ? .83 : 1)})
  was=undefined
 }
 function lights(){
  scene.traverse(o=>{if(o.isLight||o.isPoints){o.layers.enable(1);o.layers.enable(2)}})
 }
 function update(eye,onFoot){
  if(onFoot===was&&last.distanceToSquared(eye)<4)return
  was=onFoot
  last.copy(eye)
  for(const {mesh,box,range,local,proxy} of chunks){
   const visible=proxy?box.distanceToPoint(eye)>range:(!onFoot&&!local)||box.distanceToPoint(eye)<=range
   if(visible)mesh.layers.enable(0)
   else mesh.layers.disable(0)
  }
 }
 return {add,lights,update}
}
