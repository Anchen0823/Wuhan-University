import * as T from 'three'
import {shelterSnow} from './roof-snow.js'
import {bootPrint} from '../surface-kit.js'
import {wheelTracks} from './east-road.js'
import {download} from '../request.js'
import {placement,inverse} from './frame.js'
import {walker} from './walk.js'
import {readCourt} from './geometry.js'
import {plateNames,readMaps} from './maps.js'
import vertexShader from './court.vert?raw'
import fragment from './court.frag?raw'
const fragmentShader=fragment.replace('/*roadSnow*/',wheelTracks)

const assets=__COURT_ASSETS__
const surface={
 Ground:1,North:2,South:3,DrapeN:4,DrapeS:5,Pane:6,Showcase:7,Interior:8,Glazing:9,
 Leaves:10,Bark:11,Litter:12,Enamel:13,Aluminium:13,Pipe:13,Cycle:13,Metalwork:13,Type:14,Bitumen:15,Meadow:17
}
async function geometry(bytes){
 const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
 return readCourt(await new Response(stream).arrayBuffer())
}
async function texture(bytes,name,anisotropy){
 const blob=new Blob([bytes],{type:bytes[0]===0xff?'image/jpeg':'image/webp'})
 const image=new Image()
 image.src=URL.createObjectURL(blob)
 try{await image.decode()}finally{URL.revokeObjectURL(image.src)}
 // The plates are calibrated in display space. No automatic sRGB conversion.
 const map=new T.Texture(image)
 map.flipY=false
 map.anisotropy=anisotropy
 if(name==='probe'||name==='sky')map.wrapS=T.RepeatWrapping
 map.needsUpdate=true
 return map
}
async function resources(lite,anisotropy,progress){
 const keys=lite?['lite','maps-lite']:['full','maps']
 const total=assets[keys[0]].bytes+assets[keys[1]].bytes
 const counts=[0,0]
 const [mesh,entries]=await Promise.all(keys.map(async(key,i)=>{
  const data=await download(assets[key],n=>{
   counts[i]=Math.max(counts[i],n)
   progress(4+84*(counts[0]+counts[1])/total)
  })
  if(!i)return geometry(data)
  const maps=readMaps(data)
  return Promise.all(plateNames.map(async name=>[name,{value:await texture(maps[name],name,anisotropy)}]))
 }))
 return {...mesh,textures:Object.fromEntries(entries)}
}

// Only the two dorms and their courtyard fixtures belong to both views.
// The distant set, trees and sky are replaced by the actual campus at the gate.
export async function loadCourt(scene,renderer,lite,progress){
 if(typeof DecompressionStream!=='function')throw Error('gzip unavailable')
 const {meta,decode,textures}=await resources(lite,Math.min(lite?2:8,renderer.capabilities.getMaxAnisotropy()),progress)
 const room=new T.Scene(),core=new T.Group(),backdrop=new T.Group()
 for(const group of [core,backdrop]){
  group.matrix.copy(placement)
  group.matrixAutoUpdate=false
  room.add(group)
 }
 const view=new T.Matrix4(),eye=new T.Vector3(),axes=new T.Matrix3()
 const viewport=new T.Vector2(),canvasSize=new T.Vector2()
 const mirror=lite?null:new T.WebGLRenderTarget(1,1)
 const uniforms={...textures,cold:{value:false},pressure:bootPrint,eaves:{value:[]},eye:{value:eye},axes:{value:axes},canvasSize:{value:canvasSize},
  viewport:{value:viewport},sun:{value:new T.Vector3().fromArray(meta.sun)},
  mirror:{value:null},reflected:{value:false},usePlane:{value:false},linearTarget:{value:false}}
 const materials=new Map()
 function material(kind,instanced=false){
  const key=kind+(instanced?100:0)
  if(materials.has(key))return materials.get(key)
  const transparent=kind===6||kind===7
  const result=new T.RawShaderMaterial({
   glslVersion:T.GLSL3,vertexShader,fragmentShader,defines:instanced?{GROVE:1}:{},
   uniforms:{...uniforms,kind:{value:kind}},transparent,depthWrite:kind>=0&&!transparent,
   depthTest:kind>=0,side:T.DoubleSide,forceSinglePass:true
  })
  materials.set(key,result)
  return result
 }
 const floor=[],snow=[]
 let paving,panes
 for(const part of meta.parts){
  const {position,color,light,indices}=decode(part)
  if(part.m==='Ground'&&part.core)paving={position,indices}
  if(part.m==='Showcase'&&part.core)panes=position
  const g=new T.BufferGeometry()
  g.setAttribute('position',new T.BufferAttribute(position,3))
  g.setAttribute('pigment',new T.BufferAttribute(color,3,true))
  g.setAttribute('visibility',new T.BufferAttribute(light,2,true))
  g.setIndex(new T.BufferAttribute(indices,1))
  const kind=surface[part.m]||0,mat=material(kind,part.i.length>0)
  const mesh=part.i.length?new T.InstancedMesh(g,mat,part.i.length):new T.Mesh(g,mat)
  part.i.forEach((m,i)=>mesh.setMatrixAt(i,new T.Matrix4().set(...m,0,0,0,1)))
  mesh.name='C4 / '+part.m
  if(part.m==='SnowCap')snow.push(mesh)
  mesh.renderOrder=kind
  mesh.castShadow=part.core&&['North','South','Paint','Reveal','Metalwork'].includes(part.m)
  if([1,12,15,17].includes(kind)||part.m==='Chisel'||part.m==='Paving')floor.push(mesh)
  const group=part.core?core:backdrop
  // The polished concrete has a separate grade, also used by the walker.
  group.add(mesh)
 }
 const cap=shelterSnow(panes)
 uniforms.eaves.value=cap.eaves
 const white=new T.Mesh(cap.geometry,material(16))
 white.name='C4 / Canopy snow'
 white.renderOrder=5
 core.add(white)
 snow.push(white)
 const g=new T.BufferGeometry()
 g.setAttribute('position',new T.BufferAttribute(new Float32Array(9),3))
 const sky=new T.Mesh(g,material(-1))
 sky.frustumCulled=false
 sky.renderOrder=-1000
 room.add(sky)

 const normal=new T.Vector3(.0012964,.044045,.999028).normalize()
 const col=new T.Vector3()
 function update(camera,inside,near,linear,winter,layer=null){
  const parent=inside?room:scene
  if(core.parent!==parent)parent.add(core)
  core.visible=inside||near
  if(!core.visible)return
  uniforms.cold.value=winter
  for(const o of snow)o.visible=winter
  camera.updateMatrixWorld()
  view.multiplyMatrices(inverse,camera.matrixWorld)
  eye.setFromMatrixPosition(view)
  axes.setFromMatrix4(view)
  for(let i=6;i<9;i++)axes.elements[i]*=-1
  const tan=Math.tan(T.MathUtils.degToRad(camera.fov*.5))
  viewport.set(tan*camera.aspect,tan)
  renderer.getDrawingBufferSize(canvasSize)
  uniforms.linearTarget.value=!inside&&linear
  uniforms.usePlane.value=false
  if(!inside)return
  // Reflect the geometry in the plane fitted to the sloped pavement.
  // Skip the second pass on mobile and for views above the horizon.
  if(mirror&&axes.elements[8]<Math.sin(T.MathUtils.degToRad(camera.fov*.5))){
   const ratio=Math.min(.51,920/Math.max(canvasSize.x,canvasSize.y))
   mirror.setSize(Math.max(1,Math.floor(canvasSize.x*ratio)),Math.max(1,Math.floor(canvasSize.y*ratio)))
   uniforms.mirror.value=null
   uniforms.reflected.value=true
   eye.addScaledVector(normal,-2*(eye.dot(normal)+.30474))
   for(let i=0;i<9;i+=3)col.fromArray(axes.elements,i).reflect(normal).toArray(axes.elements,i)
   for(const o of floor)o.visible=false
   renderer.setRenderTarget(mirror)
   renderer.render(room,camera)
   renderer.setRenderTarget(null)
   for(const o of floor)o.visible=true
   uniforms.reflected.value=false
   uniforms.mirror.value=mirror.texture
   uniforms.usePlane.value=true
   eye.setFromMatrixPosition(view)
   axes.setFromMatrix4(view)
   for(let i=6;i<9;i++)axes.elements[i]*=-1
  }
  renderer.setRenderTarget(layer)
  renderer.render(room,camera)
 }
 return {update,walker:walker(meta,paving)}
}
