import * as T from 'three'

// Index the terrain already in the GLB. All distances here are metres in
// Three.js world coordinates (east, up, south), including dequantisation.
function heights(land){
 const {index,attributes:{position}}=land.geometry
 const cells=new Map(),step=32
 const key=(x,z)=>x+z*512
 const bin=x=>Math.floor(x/step)
 const vertices=Array.from({length:position.count},(_,i)=>
  new T.Vector3().fromBufferAttribute(position,i).applyMatrix4(land.matrixWorld))
 const indices=index.array
 for(let i=0;i<indices.length;i+=3){
  const a=vertices[indices[i]],b=vertices[indices[i+1]],c=vertices[indices[i+2]]
  const x0=bin(Math.min(a.x,b.x,c.x)),x1=bin(Math.max(a.x,b.x,c.x))
  const z0=bin(Math.min(a.z,b.z,c.z)),z1=bin(Math.max(a.z,b.z,c.z))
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
   const a=vertices[indices[i]],b=vertices[indices[i+1]],c=vertices[indices[i+2]]
   const u=b.x-a.x,v=b.z-a.z,p=c.x-a.x,q=c.z-a.z
   const det=u*q-v*p
   if(Math.abs(det)<1e-9)continue
   const f=((x-a.x)*q-(z-a.z)*p)/det
   if(f<-.0001||f>1.0001)continue
   const g=(u*(z-a.z)-v*(x-a.x))/det
   if(g>=-.0001&&f+g<=1.0001)return Math.max(.08,a.y+f*(b.y-a.y)+g*(c.y-a.y))
  }
  return 0
 }
}

export function spatialIndex(meshes,camera){
 const land=meshes.find(m=>m.material.name==='Relief')
 const ground=heights(land)
 const ray=new T.Raycaster(),point=new T.Vector3()
 const items=meshes.map(mesh=>{
  const geo=mesh.geometry
  if(!geo.boundingBox)geo.computeBoundingBox()
  return {mesh,box:geo.boundingBox.clone().applyMatrix4(mesh.matrixWorld)}
 })
 // Broad phase before testing facade triangles. Ignore the sky and tree
 // instances so a canopy doesn't steal a click on the building behind it.
 function pick(x,y){
  camera.updateMatrixWorld()
  ray.setFromCamera(new T.Vector2(2*x/innerWidth-1,1-2*y/innerHeight),camera)
  const candidates=[]
  for(const item of items){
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
 return {pick,ground}
}
