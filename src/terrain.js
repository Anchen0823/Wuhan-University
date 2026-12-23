import * as T from 'three'
import {footing} from './footing.js'

// Index the terrain already in the GLB. All distances here are metres in
// Three.js world coordinates (east, up, south), including dequantisation.
function* heights(land){
 const {index,attributes:{position}}=land.geometry
 const cells=new Map(),step=32
 const key=(x,z)=>x+z*512
 const bin=x=>Math.floor(x/step)
 const vertices=new Float32Array(position.count*3),point=new T.Vector3()
 for(let i=0;i<position.count;i++){
  if(i&&!(i%12288))yield
  point.fromBufferAttribute(position,i).applyMatrix4(land.matrixWorld).toArray(vertices,i*3)
 }
 const indices=index.array
 for(let i=0;i<indices.length;i+=3){
  if(i&&!(i%18432))yield
  const a=3*indices[i],b=3*indices[i+1],c=3*indices[i+2],v=vertices
  const x0=bin(Math.min(v[a],v[b],v[c])),x1=bin(Math.max(v[a],v[b],v[c]))
  const z0=bin(Math.min(v[a+2],v[b+2],v[c+2])),z1=bin(Math.max(v[a+2],v[b+2],v[c+2]))
  for(let x=x0;x<=x1;x++)for(let z=z0;z<=z1;z++){
   const k=key(x,z)
   if(!cells.has(k))cells.set(k,[])
   cells.get(k).push(i)
  }
 }
 return (x,z)=>{
  const cell=cells.get(key(bin(x),bin(z)))
  if(!cell||x< -1801||x>1441||z< -2251||z>1591)return 0
  for(const i of cell){
   const a=3*indices[i],b=3*indices[i+1],c=3*indices[i+2]
   const u=vertices[b]-vertices[a],v=vertices[b+2]-vertices[a+2]
   const p=vertices[c]-vertices[a],q=vertices[c+2]-vertices[a+2]
   const det=u*q-v*p
   if(Math.abs(det)<1e-9)continue
   const f=((x-vertices[a])*q-(z-vertices[a+2])*p)/det
   if(f<-.0001||f>1.0001)continue
   const g=(u*(z-vertices[a+2])-v*(x-vertices[a]))/det
   if(g>=-.0001&&f+g<=1.0001)return Math.max(.08,vertices[a+1]+f*(vertices[b+1]-vertices[a+1])+g*(vertices[c+1]-vertices[a+1]))
  }
  return 0
 }
}

function finish(task){
 for(;;){
  const {value,done}=task.next()
  if(done)return value
 }
}

export function spatialIndex(meshes,camera,fallback=()=>0){
 const land=meshes.find(m=>m.material.name==='Relief')
 const ground=land?finish(heights(land)):fallback
 const feet=footing(ground)
 const ray=new T.Raycaster(),point=new T.Vector3()
 const items=[]
 function* populate(batch){
  for(const mesh of batch){
   yield* feet.build(mesh)
   const geo=mesh.geometry
   if(!geo.boundingBox)geo.computeBoundingBox()
   items.push({mesh,box:geo.boundingBox.clone().applyMatrix4(mesh.matrixWorld)})
   yield
  }
 }
 function append(batch){finish(populate(batch))}
 append(meshes)
 // Broad phase before testing facade triangles. Ignore the sky and tree
 // instances so a canopy doesn't steal a click on the building behind it.
 function pick(x,y){
  camera.updateMatrixWorld()
  ray.setFromCamera(new T.Vector2(2*x/innerWidth-1,1-2*y/innerHeight),camera)
  const candidates=[]
  for(const item of items){
   if(!item.mesh.visible)continue
   if(!ray.ray.intersectBox(item.box,point))continue
   const near=item.box.containsPoint(camera.position)?0:point.distanceTo(camera.position)
   candidates.push({mesh:item.mesh,near})
  }
  candidates.sort((a,b)=>a.near-b.near)
  let hit
  ray.near=camera.near
  ray.far=camera.far
  for(const {mesh,near} of candidates){
   if(near>ray.far)break
   const contact=ray.intersectObject(mesh,false)[0]
   if(contact&&contact.distance<ray.far){
    hit=contact
    ray.far=contact.distance
   }
  }
  return hit
 }
 return {pick,ground,...feet,append,populate}
}

// Build the exact same triangle index over multiple frames. Keep the old
// walker live until every surface is ready to support the first step out.
export async function prepareIndex(meshes,camera,nextFrame){
 const land=meshes.find(m=>m.material.name==='Relief')
 let start=performance.now()
 async function step(task){
  for(;;){
   const {value,done}=task.next()
   if(done)return value
   if(performance.now()-start<4.25)continue
   await nextFrame()
   start=performance.now()
  }
 }
 const ground=land?await step(heights(land)):undefined
 const result=spatialIndex([],camera,ground)
 await step(result.populate(meshes))
 return result
}
