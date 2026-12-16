import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js'
import {places} from './places.js'

import {contact,surface} from './light.js'
let effect
function draw(){
 if(effect)effect.render(camera.position.distanceTo(controls.target))
 else renderer.render(scene,camera)
}

const $=id=>document.getElementById(id)
const icons={
 map:'M3 5l6-3 6 3 6-3v17l-6 3-6-3-6 3ZM9 2v17m6-14v17',
 mountain:'M2 19l8-14 5 9 3-5 5 10Zm5-9 3 2 3-2',
 info:'M12 2a10 10 0 1 0 .001 0M12 11v6m0-10v.6',
 close:'M6 6l12 12M6 18 18 6',plus:'M4 12h16M12 4v16',minus:'M4 12h16',
 camera:'M3 7h4l2-3h6l2 3h4q1 0 1 1v11H2V8q0-1 1-1ZM16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0',
 full:'M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6',
 prev:'M20 12H4m7-7-7 7 7 7',next:'M4 12h16m-7-7 7 7-7 7',
 orbit:'M5 6 2 10l5 2M2 10c2-6 18-6 20 1 1 5-6 7-11 7H8m3-3-3 3 3 3M14 11a2 2 0 1 1-4 0 2 2 0 1 1 4 0'
}
for(const el of document.querySelectorAll('[data-icon]')){
 el.insertAdjacentHTML('afterbegin','<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="'+icons[el.dataset.icon]+'"/></svg>')
 if(el.title)el.setAttribute('aria-label',el.title)
}
const V=([x,y,z])=>new T.Vector3(x,z,-y)
const scene=new T.Scene(),camera=new T.PerspectiveCamera(37,innerWidth/innerHeight,.2,10500)
scene.background=new T.Color(0xb9dbea)
scene.fog=new T.FogExp2(0xd3e3e4,.0007)
const fill=new T.HemisphereLight(0xf6f8ff,0xc9d3df,1.72)
const sun=new T.DirectionalLight(0xffefd4,2.47)
const sky=new T.DirectionalLight(0xc0e2ff,.66)
sky.position.set(4,5,-7)
scene.add(sun,sun.target,fill,sky)
let renderer,controls,current=0,tween=null,ready=false,dirty=true,previous=0,shadowRadius=0,focus=new T.Vector3(1e4,0,0)
const pickable=[],num=i=>String(i+1).padStart(2,'0')
const overview=places.length-1
const mobile=()=>innerWidth<720
const low=()=>matchMedia('(pointer:coarse)').matches||mobile()
const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches
const hashIndex=()=>Math.max(0,places.findIndex(p=>p.id===location.hash.slice(1)))
function show(index){
 current=index
 const p=places[index]
 $('place').textContent=p.title
 $('count').innerHTML='<b>'+num(index)+'</b><i></i>'+p.area
 $('desc').textContent=p.desc
 document.querySelectorAll('[data-place]').forEach(b=>{
  b.classList.toggle('active',+b.dataset.place===index)
  b.setAttribute('aria-pressed',String(+b.dataset.place===index))
 })
 const nav=document.querySelector('nav'),active=nav.children[index]
 nav.scrollTo({left:active.offsetLeft+active.offsetWidth/2-nav.clientWidth/2,behavior:reduce?'instant':'smooth'})
}
function resize(){
 camera.aspect=innerWidth/innerHeight
 renderer.setPixelRatio(Math.min(devicePixelRatio,low()?1.5:1.8))
 renderer.setSize(innerWidth,innerHeight)
 effect?.resize()
 camera.updateProjectionMatrix()
 dirty=true
}
function fly(index,instant=false){
 index=(index+places.length)%places.length
 show(index)
 if(!instant)history.replaceState(null,'','#'+places[index].id)
 const p=places[index],end=V(p.look)
 const frameWidth=index===overview ? .77 : p.id==='gate' ? 1.64 : p.id==='sakura' ? .58 : 1.13
 const scale=Math.max(1,frameWidth/camera.aspect)**.79
 const dest=V(p.eye).sub(end).multiplyScalar(scale)
 if(mobile()&&p.id==='gate')end.x+=.8
 if(instant||reduce){
  camera.position.copy(end).add(dest)
  camera.fov=p.fov;camera.updateProjectionMatrix();controls.target.copy(end)
  tween=null;controls.update()
 }else{
  const start=controls.target.clone(),a=new T.Spherical().setFromVector3(camera.position.clone().sub(start))
  const b=new T.Spherical().setFromVector3(dest)
  b.theta=a.theta+Math.atan2(Math.sin(b.theta-a.theta),Math.cos(b.theta-a.theta))
  const d=start.distanceTo(end)
  tween={start,end,a,b,begin:performance.now(),ms:Math.min(1970,880+d*.78),lift:Math.min(650,d*.32),f:camera.fov,to:p.fov}
 }
 dirty=true
}
function refreshShadow(){
 const d=camera.position.distanceTo(controls.target)
 camera.near=Math.min(7,Math.max(.075,d*.0018))
 camera.updateProjectionMatrix()
 scene.fog.density=1.05/(740+d*3.1)
 scene.background.copy(scene.fog.color).lerp(new T.Color(0x82b9d9),T.MathUtils.clamp(1-d/170,0,1))
 const span=Math.min(2450,Math.max(27,d*.72))
 if(Math.abs(span-shadowRadius)<span*.14&&focus.distanceTo(controls.target)<span*.14)return
 focus.copy(controls.target);shadowRadius=span
 sun.position.copy(focus).addScaledVector(new T.Vector3(-.85,1,.62),span+280)
 sun.target.position.copy(focus)
 const c=sun.shadow.camera
 Object.assign(c,{left:-span,right:span,top:span,bottom:-span,near:.5,far:900+span*3.4})
 c.updateProjectionMatrix()
 sun.shadow.bias=-.000085
 sun.shadow.normalBias=Math.min(.77,.011+.00049*span)
 renderer.shadowMap.needsUpdate=true
}
// Screen-space targets remain anchored to their campus positions when orbiting.
const pins=[]
function addPins(){
 const anchors={
  arts:[-276,-146,45], eng:[-278,640,36], med:[-995,1832,36],it:[-517,-1106,37],
  gate:[-701,-477,23],hill:[-176,280,76],hall:[89,-33,70],gym:[-365,64,53],
  luojia:[480,-318,108],field:[72,114,29],museum:[-231,-118,54]
 }
 for(const [id,coord] of Object.entries(anchors)){
  const i=places.findIndex(p=>p.id===id),button=document.createElement('button')
  button.className='pin';button.hidden=true;button.textContent=places[i].short
  button.onclick=()=>fly(i)
  $('stage').appendChild(button)
  pins.push({id,point:V(coord),button})
 }
}
function projectPins(){
 const d=controls.target.distanceTo(camera.position),used=[]
 const far=d>2300
 const which=far?['arts','med','it','eng','luojia']:['gate','hill','hall','gym','field','museum','luojia']
 for(const {id,point,button} of pins){
  button.hidden=true
  if(d<580||tween||!which.includes(id)||(!far&&id===places[current].id))continue
  const p=point.clone().project(camera)
  const x=(p.x+1)*innerWidth*.5,y=(1-p.y)*innerHeight*.5
  if(p.z>1||p.z<0||x<52||x>innerWidth-68||y<122||y>innerHeight-(far?105:175))continue
  if(used.some(([u,v])=>Math.abs(u-x)<88&&Math.abs(v-y)<45))continue
  button.style.left=x+'px';button.style.top=y+'px'
  button.hidden=false;used.push([x,y])
 }
}
function frame(now){
 requestAnimationFrame(frame)
 if(!ready)return
 const step=Math.min(.05,(now-previous)/1000);previous=now
 if(tween){
  const {start,end,a,b,begin,ms,lift,f,to}=tween
  const v=Math.max(0,Math.min(1,(now-begin)/ms)),t=v*v*(3-2*v),w=Math.sin(t*Math.PI)
  const s=new T.Spherical(T.MathUtils.lerp(a.radius,b.radius,t),T.MathUtils.lerp(a.phi,b.phi,t),T.MathUtils.lerp(a.theta,b.theta,t))
  controls.target.lerpVectors(start,end,t)
  camera.position.setFromSpherical(s).add(controls.target)
  camera.position.y+=w*lift
  camera.fov=T.MathUtils.lerp(f,to,t)
  if(v===1)tween=null
  dirty=true
 }
 controls.update(step)
 if(dirty){
  refreshShadow()
  $('north').firstElementChild.style.transform='rotate('+(-controls.getAzimuthalAngle())+'rad)'
  draw();projectPins()
  dirty=false
 }
}
// Use one instanced draw per prototype per district. Cull whole districts outside the view.
function plant(prototypes,rows){
 const batches=new Map()
 for(const [i,[x,y,z,h,k,v]] of rows.entries()){
  const id='Grove_'+k+'_'+v,cell=Math.floor((x+1600)/880)+8*Math.floor((y+1600)/880)
  const key=id+'-'+cell
  if(!batches.has(key))batches.set(key,{id,matrices:[]})
  const m=new T.Matrix4().makeRotationY(i*2.39996)
  m.scale(new T.Vector3(h,h,h));m.setPosition(x,z,-y)
  batches.get(key).matrices.push(m.multiply(prototypes.get(id).matrixWorld))
 }
 for(const {id,matrices} of batches.values()){
  const {geometry,material}=prototypes.get(id)
  const mesh=new T.InstancedMesh(geometry,material,matrices.length)
  matrices.forEach((m,i)=>mesh.setMatrixAt(i,m))
  mesh.computeBoundingSphere()
  mesh.castShadow=mesh.receiveShadow=true
  scene.add(mesh)
 }
}
function goTo(e){
 const r=new T.Raycaster()
 r.setFromCamera(new T.Vector2(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2),camera)
 const hit=r.intersectObjects(pickable,false)[0]
 if(!hit)return
 const offset=camera.position.clone().sub(controls.target)
 controls.target.copy(hit.point)
 camera.position.copy(hit.point).add(offset.multiplyScalar(.56))
 controls.update();dirty=true
}
function bind(){
 const nav=document.querySelector('nav')
 places.forEach((p,i)=>{
  const make=(host,label)=>{
   const b=document.createElement('button');b.innerHTML=label;b.dataset.place=i
   b.onclick=()=>{$('guide').close();fly(i)}
   host.appendChild(b);return b
  }
  make(nav,p.short)
  make($('list'),'<i>'+num(i)+'</i>'+p.short)
  const spot={arts:[44,63],eng:[49,44],it:[46,86],med:[36,15],luojia:[64,68]}[p.id]
  if(spot){
   const b=make(document.querySelector('.map'),p.short)
   b.style.left=spot[0]+'%';b.style.top=spot[1]+'%'
  }
 })
 nav.onwheel=e=>{if(Math.abs(e.deltaY)>Math.abs(e.deltaX))nav.scrollLeft+=e.deltaY}
 $('home').onclick=()=>fly(0)
 $('wide').onclick=()=>fly(overview)
 $('prev').onclick=()=>fly(current-1)
 $('next').onclick=()=>fly(current+1)
 $('directory').onclick=()=>$('guide').showModal()
 $('info').onclick=()=>$('about').showModal()
 for(const d of document.querySelectorAll('dialog')){
  d.querySelector('button').onclick=()=>d.close()
  d.onclick=e=>{if(e.target===d){
    const r=d.getBoundingClientRect()
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close()
  }}
 }
 $('north').onclick=()=>{
  tween=null
  const s=new T.Spherical().setFromVector3(camera.position.clone().sub(controls.target))
  s.theta=0;camera.position.setFromSpherical(s).add(controls.target);controls.update()
 }
 for(const [id,f] of [['zoomIn',.72],['zoomOut',1.39]])$(id).onclick=()=>{
  tween=null;camera.position.sub(controls.target).multiplyScalar(f).add(controls.target);controls.update()
 }
 $('orbit').onclick=()=>{
  controls.autoRotate=!controls.autoRotate
  $('orbit').classList.toggle('active',controls.autoRotate)
  $('orbit').setAttribute('aria-pressed',String(controls.autoRotate))
 }
 $('save').onclick=()=>{
  draw()
  renderer.domElement.toBlob(blob=>{
   const a=document.createElement('a');a.download='武汉大学-'+places[current].short+'.png'
   a.href=URL.createObjectURL(blob);a.click()
   setTimeout(()=>URL.revokeObjectURL(a.href),30000)
  })
 }
 if(!document.fullscreenEnabled)$('full').hidden=true
 $('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
 renderer.domElement.addEventListener('dblclick',goTo)
 addEventListener('resize',()=>{const was=camera.aspect;resize();if(Math.abs(was-camera.aspect)>.35)fly(current,true)})
 addEventListener('hashchange',()=>fly(hashIndex()))
 addEventListener('keydown',e=>{
  if(document.querySelector('dialog[open]'))return
  if(e.key==='ArrowLeft')fly(current-1)
  if(e.key==='ArrowRight')fly(current+1)
  if(e.key==='Home')fly(overview)
 })
}
async function setup(){
 renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'})
 $('stage').appendChild(renderer.domElement)
 resize()
 renderer.shadowMap.enabled=true
 renderer.shadowMap.type=T.PCFSoftShadowMap
 renderer.shadowMap.autoUpdate=false
 sun.castShadow=true
 const n=Math.min(renderer.capabilities.maxTextureSize,low()?2048:4096)
 sun.shadow.mapSize.set(n,n)
 controls=new OrbitControls(camera,renderer.domElement)
 controls.enableDamping=true;controls.dampingFactor=.105
 controls.maxPolarAngle=Math.PI*.492;controls.minDistance=4;controls.maxDistance=7850
 controls.autoRotateSpeed=.63
 controls.addEventListener('change',()=>{dirty=true})
 controls.addEventListener('start',()=>{tween=null})
 const progress=(amount)=>{
  document.querySelector('.meter div').style.width=amount+'%'
  $('boot').querySelector('span').textContent=amount>88?'正在绘制校园':'正在载入珞珈山　'+Math.floor(amount)+'%'
 }
 const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
 const [glb,trees]=await Promise.all([
  loader.loadAsync('./campus.glb',e=>progress(5+Math.min(84,84*e.loaded/(e.total||15500000)))),
  fetch('./groves.json').then(r=>r.json())])
 const prototypes=new Map()
 const treeMaterial=new T.MeshStandardMaterial({vertexColors:true,roughness:1})
 surface(treeMaterial,true)
 const applied=new Set()
 glb.scene.updateMatrixWorld(true)
 glb.scene.traverse(o=>{
  if(!o.isMesh)return
  if(o.name.startsWith('Grove_')){o.material=treeMaterial;prototypes.set(o.name,o);o.visible=false;return}
  const m=o.material
  if(!applied.has(m)&&['Paint','Stone','Lake','Tile'].includes(m.name)){surface(m);applied.add(m)}
  if(m.map)m.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy())
  o.castShadow=!['Relief','Lake'].includes(m.name)
  o.receiveShadow=true
  if(m.name==='Tile'){m.roughness=.53}
  if(m.name==='Lake'){m.roughness=.45}
  pickable.push(o)
 })
 scene.add(glb.scene)
 plant(prototypes,trees)
 progress(96)
 bind();addPins();fly(hashIndex(),true);refreshShadow()
 effect=contact(renderer,scene,camera);effect?.resize()
 draw()
 ready=true;progress(100)
 document.body.dataset.ready='true'
 requestAnimationFrame(frame)
 requestAnimationFrame(()=>{$('boot').classList.add('hidden');$('boot').setAttribute('aria-hidden','true')})
}
setup().catch(error=>{
 console.error(error)
 $('boot').querySelector('span').innerHTML='三维场景载入失败，请使用支持 WebGL 2 的浏览器<br><a href="">重新载入</a>　<a href="./preview.png">查看校园图片</a>'
})


