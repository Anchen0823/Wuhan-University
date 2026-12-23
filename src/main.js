import {bindDesktop} from './desktop.js'
import * as T from 'three'
import {CampusControls} from './controls.js'
import {pedestrian,eyeHeight} from './pedestrian.js'
import './route.css'
import {spatialIndex,prepareIndex} from './terrain.js'
import {createGuide} from './guide.js'
import {streamCampus} from './stream.js'
import {along,routePanel,length as routeLength} from './route.js'
import {locations as places,tourSize,indexOf,placeAt,atPoint} from './directory.js'
import {paintField} from './field.js'

import {surface,skyline} from './light.js'
import {loadSurfaces,loadPressure,primeSurfaces} from './surface-kit.js'
import {visibility} from './draw-distance.js'
import {forest} from './arbor.js'
import {understorey} from './understorey.js'
import {wetStreet} from './rain.js'
import {season,lakeside,pondReflection,accents} from './xinghu.js'
import {courtyard,local} from './c4/frame.js'
import {createDistrict} from './c4/runtime.js'
import {courtPanel} from './c4/panel.js'
let district,campus,sports,baseReady=false,action=0,waiting=false,probe
let effect,reflect,rain,illuminate,stream,trail,walker,range,heading=0,tilt=0,offTrail=false
const snowCaps=[]
function bench(phase){
 if(probe&&probe.recording&&!(phase in probe.bench))probe.bench[phase]=performance.now()
}
function follow(distance,travel=false){
 return along(distance,camera.aspect,(x,z)=>walker.sample(x,z,false),heading,tilt,travel&&!reduce)
}
function correctEye(){
 if(!controls.walk)return
 const {x,y,z}=camera.position
 const floor=walker.sample(x,z,false)
 const level=Number.isFinite(floor)?floor:controls.height(camera.position)
 if(!Number.isFinite(level)||y>=level+1.49)return
 const rise=level+eyeHeight-y
 camera.position.y+=rise
 controls.target.y+=rise
 controls.sync()
}
function draw(idle=false){
 if(probe)renderer.info.reset()
 controls.setWalk(!tween&&mode?walker:null)
 correctEye()
 const inside=district.render(camera,!!season.value,baseReady,!!effect,!!tween,mode==='route')
 const walking=!!controls.walk
 if(walking!==document.body.classList.contains('walking')){
  document.body.classList.toggle('walking',walking)
  controls.stick.set(0,0)
 }
 if(!inside){
  bench('outdoor')
  sports?.draw(camera,season.value)
  range.update(camera.position,walking&&camera.position.y<70)
  dome.position.copy(camera.position)
  reflect?.(camera,idle)
  illuminate?.(camera,controls.target)
  rain?.(camera,season.value)
  if(effect)effect.render(walking?16:camera.position.distanceTo(controls.target))
  else renderer.render(scene,camera)
  bench('campusFrame')
  district.door.overlay()
  bench('combined')
 }
 probe?.submit()
}

const $=id=>document.getElementById(id)
const icons={
 back:'M9 5 3 11l6 6M3 11h11a6 6 0 0 1 6 6v2',
 reset:'M3 10a9 9 0 1 1 2 8M3 4v6h6M12 9v6m-3-3h6',
 link:'M9 14l6-6m-4-1 2-2a4.95 4.95 0 1 1 7 7l-2 2m-5 3-2 2a4.95 4.95 0 1 1-7-7l2-2',
 search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0Zm-2 5 6 6',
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
const dome=skyline(scene)
let renderer,controls,current=0,tween=null,ready=false,dirty=true,previous=0,shadowRadius=0,focus=new T.Vector3(1e4,0,0)
const pickable=[],num=i=>String(i+1).padStart(2,'0')
const overview=tourSize-1
const mobile=()=>innerWidth<720
const low=()=>matchMedia('(pointer:coarse)').matches||mobile()
const reduce=matchMedia('(prefers-reduced-motion:reduce)').matches
let mode='',serial=0,anchor=0,modified=false,noticeTimer
const notice=msg=>{
 $('notice').textContent=msg
 $('notice').classList.add('show')
 clearTimeout(noticeTimer)
 noticeTimer=setTimeout(()=>$('notice').classList.remove('show'),1900)
}
const nextView=()=>!mode?'walk':mode==='walk'&&places[current].detail?'detail':''
function setLighting(){
 const choice=new URL(location.href).searchParams.get('season')
 const auto=lakeside.has(places[current].id)&&!!mode
 const winter=choice==='winter'||choice!=='spring'&&auto
 season.value=Number(winter)
 document.body.dataset.season=winter?'winter':'spring'
 const toggle=$('season')
 toggle.setAttribute('aria-pressed',String(winter))
 toggle.title=toggle.ariaLabel='切换到'+(winter?'春日':'雪暮')+' (T)'
 fill.intensity=winter?1.37:1.31
 fill.color.setHex(winter?0xbbcff2:0xf6f8ff)
 fill.groundColor.setHex(winter?0x9aa9c4:0xc9d3df)
 sun.intensity=winter ? .46 : 2.89
 sky.intensity=winter ? .28 : .54
 scene.fog.color.setHex(winter?0xb6c2d1:0xc4d7e4)
 for(const o of snowCaps)o.visible=winter
 renderer.shadowMap.needsUpdate=true
 dirty=true
}
// A single in-flight campus load can serve several quick navigation requests.
// Only the last destination can move the camera or update browser history.
function requestedWinter(){
 return new URLSearchParams(location.search).get('season')==='winter'
}
function areaProgress(n){
 if(waiting)$('loadingArea').textContent='正在接入校园地图　'+Math.floor(n)+'%'
}
function requestScene(jobs,apply){
 const id=++action
 const label=$('loadingArea')
 if(waiting){
  label.hidden=true
  waiting=false
 }
 if(!jobs.length){label.textContent='正在载入附近建筑';apply();return}
 waiting=true
 label.textContent=baseReady?'正在载入 20 舍庭院':'正在接入校园地图'
 label.hidden=false
 Promise.all(jobs).then(()=>{
  if(id!==action)return
  if(!baseReady&&!district.walker)return campus(places[indexOf('c4')])
 }).then(()=>{
  if(id!==action)return
  waiting=false
  label.hidden=true
  label.textContent='正在载入附近建筑'
  apply()
 }).catch(error=>{
  console.warn('Could not connect campus',error)
  if(id!==action)return
  waiting=false
  label.hidden=true
  notice('校园地图加载失败，可重新点选')
 })
}
function toggleLighting(){
 const winter=!season.value
 const jobs=[]
 if(winter&&!baseReady)jobs.push(loadPressure(renderer,district.lite))
 if(places[current].id==='c4'&&!district.walker)jobs.push(district.ensure(undefined,true))
 requestScene(jobs,()=>{
  const u=new URL(location.href)
  u.searchParams.set('season',winter?'winter':'spring')
  history.replaceState(history.state,'',u)
  show(current)
  notice(winter?'雪暮 · 湖畔灯火':'春日 · 晴空')
 })
}
function show(index){
 current=index
 setLighting()
 const p=places[index]
 const onFoot=p.id==='c4'&&mode==='walk'&&!!district.walker
 if(ready&&baseReady&&!onFoot)stream.select(p)
 if(onFoot)stream.suspend()
 $('angles').hidden=!onFoot
 if(index<tourSize)anchor=index
 else{
  const area=indexOf(({信息学部:'it',医学部:'med',文理学部:'arts',工学部:'eng'})[p.area])
  if(area>=0)anchor=area
 }
 $('back').hidden=serial<1
 $('place').textContent=p.title
 $('place').classList.toggle('long',p.title.length>9)
 $('count').innerHTML='<b>'+(index<tourSize?num(index):'地图')+'</b><i></i>'+p.area
 $('desc').textContent=mode==='walk'?(low()?'摇杆行走，单指转向，双指缩放。拉远可看全貌。':'移动鼠标转头，单击锁定，Esc 释放。WASD 行走，Shift 快走。'):p.desc
 $('viewpoint').hidden=!p.walk
 $('startRoute').hidden=!['it','c4','west-lab','west-road','xinghu','lake-road','zhuyuan'].includes(p.id)
 const next=nextView()
 const label=next==='walk'?'地面视角':next==='detail'?p.feature:lakeside.has(p.id)||p.id==='west-road'?'返回全貌':p.id==='zhuyuan'?'操场全貌':'建筑全貌'
 $('viewpoint').querySelector('span').textContent=label
 $('viewpoint').title='切换到'+$('viewpoint').querySelector('span').textContent+' (V)'
 document.querySelectorAll('[data-place]').forEach(b=>{
  b.classList.toggle('active',+b.dataset.place===index)
  b.setAttribute('aria-pressed',String(+b.dataset.place===index))
 })
 const nav=document.querySelector('nav'),active=nav.children[anchor]
 nav.scrollTo({left:active.offsetLeft+active.offsetWidth/2-nav.clientWidth/2,behavior:reduce?'instant':'smooth'})
}
function resize(){
 camera.aspect=innerWidth/innerHeight
 const light=district?.lite||low()
 renderer.setPixelRatio(Math.min(devicePixelRatio,light?1.5:1.8,Math.sqrt((light?1540000:window.__WHU_LOCAL__?5220000:3040000)/(innerWidth*innerHeight))))
 renderer.setSize(innerWidth,innerHeight)
 effect?.resize()
 camera.updateProjectionMatrix()
 dirty=true
}
const pose=()=>[...camera.position.toArray(),...controls.target.toArray(),camera.fov]
const route=(i,v)=>'#'+places[i].id+(v?'/'+v:'')
const coords=p=>p.map(x=>Number(x.toFixed(3))).join(',')
function validPose(arr){
 if(!Array.isArray(arr)||arr.length!==7||!arr.every(Number.isFinite))return false
 const [x,h,z,a,b,c,f]=arr,d=Math.hypot(x-a,h-b,z-c)
 return f>=10&&f<=100&&d>=3.99&&d<=7851&&Math.abs(a)<=2000&&Math.abs(c)<=2450&&b>=-18&&b<175&&h>0&&h<=8200
}
function orbit(on){
 controls.autoRotate=on
 $('orbit').classList.toggle('active',on)
 $('orbit').setAttribute('aria-pressed',String(on))
}
function interrupt(){
 trail?.pause()
 if(mode==='route'&&controls.walk){
  offTrail=true
  trail.track(camera.position.x,-camera.position.z)
 }
 tween=null
 if(controls.autoRotate)orbit(false)
 modified=true
}
function preset(index,viewMode){
 if(viewMode==='route')return follow(trail.distance)
 const p=places[index],view=viewMode?p[viewMode]:p
 const end=V(view.look)
 const width=index===overview ? .77 : p.id==='gate' ? 1.64 : p.id==='sakura' ? .58 : 1.13
 const underTrees=viewMode||p.id==='coffee'||p.id==='lake-road'
 const scale=underTrees?1:Math.max(1,width/camera.aspect)**.79
 const dest=V(view.eye).sub(end).multiplyScalar(scale).add(end)
 // Place ordinary sidewalk starts at walking height on the actual road.
 // Keep the original court camera, elevated and water compositions intact.
 if(viewMode==='walk'&&p.id!=='c4'){
  const h=walker?.sample(dest.x,dest.z,false)
  const dy=h+eyeHeight-dest.y
  if(Number.isFinite(dy)&&Math.abs(dy)<.42){dest.y+=dy;end.y+=dy}
 }
 // On phones widen the ground lens without moving through buildings behind it.
 const fov=underTrees?Math.min(93,view.fov*Math.max(1,1.24/camera.aspect)**.687):view.fov
 if(mobile()&&p.id==='gate'){end.x+=.8;dest.x+=.8}
 // The wide shot deliberately places the pavilion on the right third.
 // On a narrow screen bring it clear of the tools without changing the eye.
 if(p.id==='xinghu'&&viewMode==='walk'){
  const center=V(p.detail.look)
  center.y=end.y
  end.lerp(center,1-T.MathUtils.smoothstep(camera.aspect,.55,1.37))
 }
 return [...dest.toArray(),...end.toArray(),fov]
}
function glide(arr,instant=false,local=false){
 const end=new T.Vector3().fromArray(arr,3)
 const dest=new T.Vector3().fromArray(arr).sub(end)
 const fov=arr[6]
 if(instant||reduce){
  camera.position.fromArray(arr)
  camera.fov=fov
  controls.target.copy(end)
  camera.updateProjectionMatrix()
  controls.sync();tween=null
 }else{
  const start=controls.target.clone(),a=new T.Spherical().setFromVector3(camera.position.clone().sub(start))
  const b=new T.Spherical().setFromVector3(dest)
  b.theta=a.theta+Math.atan2(Math.sin(b.theta-a.theta),Math.cos(b.theta-a.theta))
  const d=start.distanceTo(end)
  const crossing=courtyard(camera.position)!==courtyard(new T.Vector3().fromArray(arr))
  const ms=crossing?Math.min(1850,1160+d*.53):local?435:Math.min(1520,610+d*.68+Math.abs(a.radius-b.radius)*.13)
  const lift=Math.max(crossing?42:0,local?0:Math.min(515,d*.32))
  tween={start,end,a,b,begin:performance.now(),ms,lift,f:camera.fov,to:fov,goal:arr}
 }
 dirty=true
}
function fly(i,instant=false,desired,custom=null,record='push',distance=0){
 const index=i<0||i>=places.length?0:i
 const p=places[index]
 if(desired===undefined)desired=p.id==='c4'?'walk':''
 const walk=p.id==='c4'&&desired==='walk'&&(!custom||courtyard(new T.Vector3().fromArray(custom)))
 const court=p.id==='c4'||p.id==='west-road'&&desired==='route'&&distance<150
 const jobs=[]
 if(court&&!district.walker&&(ready||!district.failed))jobs.push(district.ensure(undefined,ready))
 if(!baseReady&&(!walk||district.failed))jobs.push(campus(p,areaProgress))
 else if(!baseReady&&requestedWinter())jobs.push(loadPressure(renderer,district.lite))
 requestScene(jobs,()=>arrive(index,instant,desired,custom,record,distance))
}
function arrive(index,instant,desired,custom,record,distance){
 const p=places[index]
 const follow=desired==='route'&&p.id==='west-road'
 const next=follow?'route':(desired==='walk'||desired==='detail')&&p[desired]?desired:''
 const hash=route(index,next)+(custom?'@'+coords(custom):'')
 const repeat=index===current&&next===mode
 if(record==='push'&&hash!==location.hash&&!(repeat&&!custom&&modified)){
  // Save the view we are leaving, even when it no longer matches a preset.
  history.replaceState({whu:serial,pose:tween?.goal||pose(),anchor,modified,distance:trail.distance,offTrail:offTrail||!!heading||!!tilt},'')
  history.pushState({whu:++serial},'',hash)
 }else if(record!=='restore'){
  history.replaceState({whu:serial},'',hash)
 }
 controls.stop();orbit(false)
 district.door.reset()
 heading=tilt=0
 offTrail=false
 trail.hide()
 mode=next;modified=!!custom
 if(mode){
  controls.cursorFree=false
  controls.mouseReady=false
 }
 show(index)
 if(follow){
  const manual=!!custom&&history.state?.offTrail
  trail.start(distance,!manual&&!reduce&&record==='push',manual)
  if(manual){
   offTrail=true
   trail.track(custom[0],-custom[2])
   glide(custom,instant)
  }
  return
 }
 const destination=custom||preset(index,mode)
 const insideNow=district.inside&&courtyard(new T.Vector3().fromArray(destination))
 glide(destination,instant||insideNow,repeat&&!!custom)
}
function restore(instant=false){
 if(!location.hash)history.replaceState(history.state,'','#c4/walk')
 const [path,data]=location.hash.slice(1).split('@')
 let [id,view]=path.split('/')
 // Preserve the earlier map-only pavilion bookmark.
 if(id==='w1444077815'){id='xinghu';view='detail'}
 const state=history.state||{}
 serial=Number.isSafeInteger(state.whu)?state.whu:0
 if(Number.isInteger(state.anchor)&&state.anchor>=0&&state.anchor<tourSize)anchor=state.anchor
 const arr=validPose(state.pose)?state.pose:data?.split(',').map(Number)
 const idx=indexOf(id)
 const distance=state.distance??Number(data)
 fly(Math.max(0,idx),instant,view||'',idx>=0&&validPose(arr)?arr:null,'restore',
     Number.isFinite(distance)?T.MathUtils.clamp(distance,0,routeLength):0)
 if(typeof state.modified==='boolean')modified=state.modified
 if(!Number.isInteger(state.whu))history.replaceState({whu:serial},'')
}
function currentView(){
 const url=new URL(location.href)
 const followOnly=mode==='route'&&!offTrail&&!heading&&!tilt
 url.hash=route(current,mode==='route'&&!followOnly?'walk':mode)+'@'+(followOnly?trail.distance.toFixed(2):coords(tween?.goal||pose()))
 return url.href
}
function goToCode(value){
 const match=/^(?:\?season=(spring|winter))?#([\w-]+)(?:\/(walk|detail|route))?(?:@([0-9.,-]+))?$/.exec(value)
 if(!match)return false
 const [,weather,id,view,data]=match,idx=indexOf(id)
 if(idx<0||view==='route'&&id!=='west-road'||view&&view!=='route'&&!places[idx][view])return false
 const arr=data?.split(',').map(Number)
 const follow=view==='route'
 if(arr&&(follow?arr.length!==1||!Number.isFinite(arr[0])||arr[0]<0||arr[0]>routeLength:!validPose(arr)))return false
 const url=new URL(location.href)
 if(weather)url.searchParams.set('season',weather)
 else url.searchParams.delete('season')
 // A saved view can be the same location in different light.
 history.replaceState({whu:serial,pose:tween?.goal||pose(),anchor,modified,distance:trail.distance,offTrail:offTrail||!!heading||!!tilt},'')
 url.hash=value.slice(value.indexOf('#'))
 history.pushState({whu:++serial},'',url)
 restore()
 return true
}
async function share(){
 const url=new URL(currentView())
 try{
  await navigator.clipboard.writeText(url.href)
  notice('已复制当前视角链接')
 }catch{
  $('url').value=url.href
  $('copy').showModal()
  $('url').select()
 }
}
function highlight(){
 const layer=$('selection'),p=places[current]
 if(!p.ring||tween){layer.setAttribute('hidden','');return}
 const vertices=p.ring.map(([x,y])=>V([x,y,p.roof+.45]).project(camera))
 if(vertices.some(v=>v.z< -1||v.z>1)){layer.setAttribute('hidden','');return}
 layer.removeAttribute('hidden')
 layer.firstElementChild.setAttribute('d','M'+vertices.map(v=>
  ((v.x+1)*innerWidth*.5).toFixed(1)+','+((1-v.y)*innerHeight*.5).toFixed(1)).join('L')+'Z')
}
function refreshShadow(){
 const onFoot=!!mode&&!tween
 const d=onFoot?16:camera.position.distanceTo(controls.target)
 const center=onFoot?controls.target.clone().sub(camera.position).setLength(11).add(camera.position):controls.target
 camera.near=Math.min(7,Math.max(.075,d*.0018))
 camera.updateProjectionMatrix()
 scene.fog.density=(season.value?1.35:1.05)/((season.value?362:740)+d*3.1)
 scene.background.copy(scene.fog.color).lerp(new T.Color(0x82b9d9),T.MathUtils.clamp(1-d/170,0,1))
 const span=Math.min(2450,Math.max(27,d*.72))
 if(Math.abs(span-shadowRadius)<span*.14&&focus.distanceTo(center)<span*.14)return
 focus.copy(center);shadowRadius=span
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
  c4:[-998.2,-1139.5,37.5],'west-lab':[-927,-1136,63],
  cs:[-772,102,40],zall:[-782,-78,38],lei:[-794,-340,59],zhenhua:[-633,-324,43],
  zhuyuan:[-411,-1107,26],'it-library':[-412,-950,43],liesmars:[-502,-1152,35],
  xinghu:[-577.45,-1147.45,21.6],coffee:[-553.5,-1091,22],grove:[-612,-1169,23],
  stonegarden:[-592,-1115,17.9],'lake-road':[-603,-1101,20],
  arts:[-276,-146,45], eng:[-278,640,36], med:[-995,1832,36],it:[-517,-1106,37],
  gate:[-701,-477,23],hill:[-176,280,76],hall:[89,-33,70],gym:[-365,64,53],
  science:[54,265,47],sakura:[-158,193,34],library:[-176,280,64],
  luojia:[480,-318,108],field:[72,114,29],museum:[-231,-118,54]
 }
 for(const [id,coord] of Object.entries(anchors)){
  const i=places.findIndex(p=>p.id===id),button=document.createElement('button')
  button.className='pin';button.hidden=true;button.textContent=places[i].short
  button.onclick=()=>fly(i)
  $('stage').appendChild(button)
  pins.push({id,i,point:V(coord),button})
 }
}
function projectPins(){
 const d=controls.target.distanceTo(camera.position),used=[]
 const far=d>2300
 const which=far?['arts','med','it','eng','luojia']:['c4','west-lab','cs','zall','lei','zhenhua','zhuyuan','it-library','xinghu','liesmars','grove','coffee','stonegarden','lake-road','gate',d>530?'hill':'library','hall','gym','field','museum','luojia','science','sakura']
 for(const {id,i,point,button} of pins){
  button.hidden=true
  if(d<(lakeside.has(id)?86:places[i].walk?265:345)||tween||!which.includes(id)||(!far&&i===current))continue
  const p=point.clone().project(camera)
  const x=(p.x+1)*innerWidth*.5,y=(1-p.y)*innerHeight*.5
  const half=places[i].short.length*(mobile()?5.5:6.5)+15
  if(p.z>1||p.z<0||x<half+6||x>innerWidth-half-6||y<(mobile()?104:122)||y>innerHeight-(mobile()?207:far?105:175))continue
  if(x+half>innerWidth-(mobile()?62:innerWidth*.04+58)&&y>innerHeight*.45-178&&y<innerHeight*.45+231)continue
  if(used.some(([u,v,r])=>Math.abs(u-x)<r+half+5&&Math.abs(v-y)<43))continue
  button.style.left=x+'px';button.style.top=y+'px'
  button.hidden=false;used.push([x,y,half])
 }
}
function frame(now){
 requestAnimationFrame(frame)
 if(!ready)return
 const step=Math.max(0,Math.min(.066,(now-previous)/1000));previous=now
 if(mode==='route'&&!tween)trail.tick(step)
 if(tween){
  const {start,end,a,b,begin,ms,lift,f,to}=tween
  const v=Math.max(0,Math.min(1,(now-begin)/ms)),t=v*v*(3-2*v),w=Math.sin(t*Math.PI)
  const s=new T.Spherical(T.MathUtils.lerp(a.radius,b.radius,t),T.MathUtils.lerp(a.phi,b.phi,t),T.MathUtils.lerp(a.theta,b.theta,t))
  controls.target.lerpVectors(start,end,t)
  camera.position.setFromSpherical(s).add(controls.target)
  camera.position.y+=w*lift
  const support=mode?walker.sample(camera.position.x,camera.position.z,false):NaN
  const floor=Number.isFinite(support)?support:controls.height(camera.position)
  camera.position.y=Math.max(camera.position.y,floor+(mode?1.49:.86))
  camera.fov=T.MathUtils.lerp(f,to,t)
  if(v===1)tween=null
  controls.sync()
 }else controls.step(step)
 if(dirty){
  refreshShadow()
  $('north').firstElementChild.style.transform='rotate('+controls.getAzimuthalAngle()+'rad)'
  draw();projectPins();highlight()
  if(baseReady&&!district.inside&&!tween&&(modified||mode==='route'))stream.move(controls.target.x,-controls.target.z,controls.radius)
  dirty=district.door.fading
 }else if(!reduce&&!district.inside&&(reflect?.tick(now)||sports?.tick(now)))draw(true)
}
function focusPoint(hit){
 if(!hit)return
 const target=hit.point
 const offset=camera.position.clone().sub(controls.target)
 offset.setLength(Math.max(5,Math.min(offset.length()*.56,hit.distance*.72)))
 const eye=target.clone().add(offset)
 eye.y=Math.max(eye.y,controls.height(eye)+1.2)
 fly(current,false,mode,[...eye.toArray(),...target.toArray(),camera.fov])
}
function select(hit){
 const i=placeAt(hit)
 if(i>=0&&i!==current)fly(i)
}
function mapMove(x,y){
 const i=atPoint(x,y,6)
 if(i>=0){fly(i);return}
 if(!baseReady){
  requestScene([campus(places[overview],areaProgress)],()=>mapMove(x,y))
  return
 }
 const z=controls.index.ground(x,-y)
 const d=mobile()?560:370
 fly(overview,false,'',[x,z+d,-y+d*.63,x,z,-y,41])
}
function bind(){
 document.querySelector('.kicker').append($('startRoute'))
 trail=routePanel({
  seek:(distance,travel,rejoin=false)=>{
   if(!travel){
    controls.stop(false);orbit(false)
    heading=tilt=0
   }
   offTrail=false
   const dest=follow(distance,travel)
   glide(dest,!rejoin,rejoin&&Math.hypot(dest[0]-camera.position.x,dest[2]-camera.position.z)<6)
  },
  close:()=>{if(serial>0)history.back();else fly(indexOf('c4'),true,'',null,'reset')}
 })
 $('startRoute').onclick=()=>fly(indexOf('west-road'),true,'route')
 const nav=document.querySelector('nav')
 for(let i=0;i<tourSize;i++){
  const b=document.createElement('button')
  b.textContent=places[i].short;b.dataset.place=i
  b.onclick=()=>fly(i)
  nav.append(b)
 }
 const openGuide=createGuide({choose:(i,v)=>fly(i,false,v||undefined),move:mapMove})
 const chooseAngle=n=>{
  if(!district.walker)return
  fly(indexOf('c4'),true,'walk',n?district.walker.pose(n,camera.aspect):null)
 }
 courtPanel(controls,chooseAngle,()=>{trail.pause();controls.stop();orbit(false)})
 const guide=focusSearch=>{
  controls.stop();orbit(false)
  trail.pause();openGuide(current,mode,controls.target,focusSearch)
 }
 const move=step=>fly((anchor+tourSize+step)%tourSize)
 const reset=()=>fly(current,false,mode,null,'reset')
 const fadeEdges=()=>{
  nav.classList.toggle('before',nav.scrollLeft>1)
  nav.classList.toggle('after',nav.scrollWidth-nav.clientWidth-nav.scrollLeft>1)
 }
 nav.addEventListener('scroll',fadeEdges,{passive:true})
 new ResizeObserver(fadeEdges).observe(nav)
 fadeEdges()
 nav.onwheel=e=>{if(Math.abs(e.deltaY)>Math.abs(e.deltaX))nav.scrollLeft+=e.deltaY}
 $('home').onclick=()=>fly(0)
 $('viewpoint').onclick=()=>fly(current,false,nextView())
 $('wide').onclick=()=>fly(overview)
 $('back').onclick=()=>{if(serial>0)history.back()}
 $('reset').onclick=reset
 $('share').onclick=share
 $('season').onclick=toggleLighting
 $('prev').onclick=()=>move(-1)
 $('next').onclick=()=>move(1)
 $('directory').onclick=()=>guide(!low())
 $('info').onclick=()=>{trail.pause();controls.stop();orbit(false);$('about').showModal()}
 for(const d of document.querySelectorAll('dialog')){
  d.querySelector('button').onclick=()=>d.close()
  d.onclick=e=>{if(e.target===d){
    const r=d.getBoundingClientRect()
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)d.close()
  }}
 }
 $('north').onclick=()=>{
  controls.interrupt()
  if(controls.walk){
   controls.turn(-controls.getAzimuthalAngle())
   return
  }
  const s=new T.Spherical().setFromVector3(camera.position.clone().sub(controls.target))
  s.theta=0
  const end=new T.Vector3().setFromSpherical(s).add(controls.target)
  glide([...end.toArray(),...controls.target.toArray(),camera.fov],false,true)
 }
 for(const [id,f] of [['zoomIn',.75],['zoomOut',4/3]])$(id).onclick=()=>controls.zoomBy(f)
 $('orbit').onclick=()=>{
  trail.pause();controls.stop()
  if(!controls.autoRotate){
   modified=true
   orbit(true)
  }else orbit(false)
 }
 $('save').onclick=()=>{
  draw()
  renderer.domElement.toBlob(blob=>{
   const label=mode==='detail'?'-'+places[current].feature:mode?'-地面':''
   const a=document.createElement('a');a.download='武汉大学-'+places[current].short+label+'.png'
   a.href=URL.createObjectURL(blob);a.click()
   setTimeout(()=>URL.revokeObjectURL(a.href),30000)
  })
 }
 if(!document.fullscreenEnabled)$('full').hidden=true
 $('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
 addEventListener('resize',()=>{
  const was=camera.aspect
  resize()
  if(Math.abs(was-camera.aspect)>.2&&!modified)glide(preset(current,mode),true)
 })
 addEventListener('popstate',()=>{
  document.querySelector('dialog[open]')?.close()
  restore()
 })
 addEventListener('keydown',e=>{
  if(e.defaultPrevented||e.isComposing||e.altKey||document.querySelector('dialog[open]'))return
  const key=e.key.toLowerCase()
  if(key==='/'||((e.ctrlKey||e.metaKey)&&key==='k')){
   e.preventDefault();guide(true);return
  }
  if(e.ctrlKey||e.metaKey)return
  if(e.target===$('routeSlider')&&key.startsWith('arrow'))return
  if(key==='escape'&&controls.locked){e.preventDefault();controls.releaseMouse();return}
  if(controls.key(e)||e.repeat)return
  if(key==='h')document.body.classList.toggle('clean')
  else if(key==='escape'&&document.body.classList.contains('clean'))document.body.classList.remove('clean')
  else if(controls.walk&&places[current].id==='c4'&&/^[1-5]$/.test(key))chooseAngle(Number(key)-1)
  else if(key==='arrowleft')move(-1)
  else if(key==='arrowright')move(1)
  else if(key==='home')fly(overview)
  else if(key==='v'&&mode==='route')$('routeClose').click()
  else if(key==='v'&&places[current].walk)fly(current,false,nextView())
  else if(key==='r')reset()
  else if(key==='t')toggleLighting()
  else if(key==='m')guide(false)
  else if(key==='escape'){
   controls.stop()
   if(controls.autoRotate||trail.running||tween){interrupt();e.preventDefault()}
   else if(controls.walk&&!controls.cursorFree){
    controls.cursorFree=true
    notice('单击画面继续转头')
   }
   return
  }
  else return
  e.preventDefault()
 })
}
async function setup(){
 renderer=new T.WebGLRenderer({antialias:true,powerPreference:'high-performance'})
 const shaderErrors=[]
 if(window.__WHU_VERIFY__){
  renderer.info.autoReset=false
  renderer.debug.onShaderError=(gl,program,v,f)=>{
   shaderErrors.push([gl.getProgramInfoLog(program),gl.getShaderInfoLog(v),gl.getShaderInfoLog(f)])
  }
 }
 district=createDistrict(scene,renderer,()=>{dirty=true},notice)
 range=visibility(scene,district.lite)
 const plant=forest(scene,range,district.lite)
 $('stage').appendChild(renderer.domElement)
 resize()
 renderer.shadowMap.enabled=true
 renderer.shadowMap.type=T.PCFSoftShadowMap
 renderer.shadowMap.autoUpdate=false
 sun.castShadow=true
 const n=Math.min(renderer.capabilities.maxTextureSize,district.lite?2048:4096)
 sun.shadow.mapSize.set(n,n)
 // Control bindings are installed after the geometry index is ready.
 const progress=(amount)=>{
  document.querySelector('.meter div').style.width=amount+'%'
  const name=document.documentElement.classList.contains('arrival')?'20 舍庭院':'珞珈山'
  $('boot').querySelector('span').textContent=amount>88?'正在绘制校园':'正在载入'+name+'　'+Math.floor(amount)+'%'
 }
 const treeMaterial=new T.MeshStandardMaterial({vertexColors:true,roughness:1})
 surface(treeMaterial,true)
 const applied=new Set()
 let index,plantings,shrubAtlas
 const nextFrame=()=>new Promise(resolve=>requestAnimationFrame(resolve))
 const nearCourt=()=>!!mode&&camera.position.y<52&&camera.position.x< -819
 stream=streamCampus(async(glb,trees,key)=>{
  bench(key+'Decoded')
  plantings=trees
  const batch=[],prototypes=new Map()
  let pond,athletes,trackFloor
   glb.scene.updateMatrixWorld(true)
   glb.scene.traverse(o=>{
    if(!o.isMesh)return
    if(o.name.startsWith('Grove_')){o.material=treeMaterial;prototypes.set(o.name,o);o.visible=false;return}
    if(o.name.startsWith('竹园操场')){
     if(o.name.includes('课间')){athletes=o;return}
     if(o.material.name==='Track'){
      paintField(o,renderer,district.lite)
      trackFloor=new T.Box3().setFromObject(o,true).max.y
     }
    }
    const m=o.material
    if(!applied.has(m)){
     surface(m,m.name==='Foliage')
     applied.add(m)
    }
    if(m.name==='Pond')pond=o
    if(m.name==='SnowCap'){snowCaps.push(o);o.visible=!!season.value}
    if(m.map)m.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy())
    o.castShadow=!['Relief','Lake','Track','Pond','Showcase','LampStrip','WindowLight','Drain','Marking'].includes(m.name)
    o.receiveShadow=true
    if(m.name==='Tile'){m.roughness=.53}
    if(m.name==='Drain'){m.roughness=.68;m.metalness=.29}
    if(m.name==='Marking'){m.roughness=.84}
    if(m.name==='CarPaint'){m.roughness=.28;m.metalness=.184}
    if(m.name==='Lake'){m.roughness=.45}
    district.register(o)
    range.add(o)
    batch.push(o)
   })
   scene.add(glb.scene)
   if(athletes&&Number.isFinite(trackFloor)){
    try{
     const {athletics}=await import('./people/athletics.js')
     sports=athletics(scene,athletes,district.lite,reduce,trackFloor,!!window.__WHU_VERIFY__)
    }catch(error){console.warn('Using still figures',error)}
   }
   if(pond)reflect=pondReflection(pond,scene,renderer,district.lite||low(),batch)
  bench(key+'Attached')
  if(prototypes.size)shrubAtlas=await plant(prototypes,trees,ready&&!baseReady?nextFrame:null)||shrubAtlas
  bench(key+'Planted')
  if(index)index.append(batch)
  else pickable.push(...batch)
  renderer.shadowMap.needsUpdate=dirty=true
 },notice,nearCourt)
 const contactLight=async()=>{
  if(district.lite||effect)return
  try{
   const {contact}=await import('./contact.js')
   bench('ao')
   effect=contact(renderer,scene,camera)
   effect?.resize()
   dirty=true
  }catch(error){console.warn('Ambient occlusion unavailable',error)}
 }
 const firstPath=(location.hash.slice(1)||'c4/walk').split('@')[0]
 const first=places[Math.max(0,indexOf(firstPath.split('/')[0]))]
 let booting
 campus=(place,report=()=>{})=>{
   if(!booting)booting=Promise.all([stream.boot(place,report,ready||/\/(walk|detail|route)$/.test(firstPath)),loadSurfaces(renderer,district.lite)]).then(async()=>{
   bench('index')
   const walking=ready&&district.inside
   const pending=walking?prepareIndex(pickable,camera,nextFrame):spatialIndex(pickable,camera)
   // Three includes the light count in its program cache key. Even lamps
   // set to zero must be in the scene before the compile pass.
   illuminate??=accents(scene,district.lite||low())
   rain??=wetStreet(renderer,scene,district.lite||low())
   range.lights()
   if(walking)await Promise.all([nextFrame(),contactLight()])
   // Shader compilation runs at the same time as collision preparation.
   const uploading=walking&&primeSurfaces(renderer,nextFrame,[
    shrubAtlas?.map,pickable.find(m=>m.material.name==='Relief')?.material.map
   ]).then(()=>bench('uploaded'))
   const compiling=walking&&(effect?effect.prepare():renderer.compileAsync(scene,camera))
   bench(renderer.extensions.has('KHR_parallel_shader_compile')?'parallel':'serial')
   const finished=await pending
   bench('collision')
   finished.trunks(plantings)
   if(walking)await nextFrame()
   if(shrubAtlas)understorey(scene,range,district.lite,shrubAtlas,finished.ground)
   if(walking)await nextFrame()
   if(compiling)await Promise.all([compiling,uploading])
   bench('compiled')
   index=finished
   if(controls)controls.index=index
   bench('ready')
   baseReady=true
   dirty=true
   document.body.dataset.campus='ready'
   // A map jump has no live courtyard to keep rendering.
   if(!walking&&!district.lite)requestAnimationFrame(contactLight)
  }).catch(error=>{booting=null;throw error})
  return booting
 }
 const startsInside=firstPath==='c4/walk'
 const shared=location.hash.split('@')[1]?.split(',').map(Number)
 const initial=validPose(history.state?.pose)?history.state.pose:shared
 const outside=validPose(initial)&&!courtyard(new T.Vector3().fromArray(initial))
 if(startsInside&&!outside){
  await Promise.all([district.ensure(progress),requestedWinter()&&loadPressure(renderer,district.lite)])
  if(!district.walker)await campus(first,progress)
 }else{
  const jobs=[campus(first,progress)]
  if(first.id==='c4'||firstPath==='west-road/route'&&!(Number(shared?.[0])>150))jobs.push(district.ensure())
  await Promise.all(jobs)
 }
 progress(96)
 const fallback=()=>spatialIndex([],camera,district.walker?.ground)
 const exitGate=()=>{
  if(waiting||places[current].id!=='c4'||mode!=='walk')return
  const road=indexOf('west-road')
  // Retain the exact crossing point, held keys, gaze and cursor capture.
  // Route playback starts only when the walker chooses Play.
  requestScene(baseReady?[]:[campus(places[road],areaProgress)],()=>{
   history.replaceState({whu:serial,pose:pose(),anchor,modified:true},'')
   history.pushState({whu:++serial},'','#west-road/route@17.4')
   mode='route';offTrail=true
   show(road)
   trail.start(17.4,false,true)
   trail.track(camera.position.x,-camera.position.z)
   dirty=true
  })
 }
 walker=pedestrian(()=>index,()=>district.walker,exitGate,reduce)
 const pullBack=()=>{if(!waiting)fly(current,false,'')}
 const land=()=>{
  const eye=camera.position
  if(Number.isFinite(walker.sample(eye.x,eye.z)))return
  // Some photographic compositions (e.g. the pavilion across the pond)
  // intentionally have no land beneath the lens. Start on the nearest
  // unobstructed walkway, preserving the selected viewing direction.
  for(let r=.25;r<=20;r+=.25){
   const count=Math.ceil(2*Math.PI*r/.28)
   for(let i=0;i<count;i++){
    const x=eye.x+r*Math.cos(i*2*Math.PI/count),z=eye.z+r*Math.sin(i*2*Math.PI/count)
    const h=walker.sample(x,z)
    if(!Number.isFinite(h))continue
    const delta=new T.Vector3(x,h+eyeHeight,z).sub(eye)
    controls.target.add(delta);eye.add(delta);controls.sync()
    walker.reset()
    if(r>1)notice('已在附近步道落脚')
    return
   }
  }
 }
 const look=(yaw,pitch)=>{
  if(!trail.running)return false
  heading+=yaw;tilt=T.MathUtils.clamp(tilt+pitch,-1.41,1.41)
  dirty=true
  return true
 }
 const walked=()=>{
  // Keep the original fast courtyard startup. Approach the east gate on
  // foot before fetching the continuation, using the same in-flight load
  // as a manual jump or a fast crossing on an unprimed profile.
  if(!waiting&&mode==='walk'&&places[current].id==='c4'&&camera.position.x> -982&&controls.velocity.x>.02){
   const p=local(camera.position)
   if(p.y> -23.6&&p.y< -15.66){
    if(!baseReady&&!booting)campus(places[indexOf('west-road')]).catch(()=>{})
    if(p.x>20.1&&district.inside)district.door.prepare()
   }
  }
  if(mode!=='route')return
  offTrail=true
  trail.track(camera.position.x,-camera.position.z)
 }
 controls=new CampusControls(camera,$('stage'),index||fallback(),
  {change:()=>{dirty=true},interrupt,focus:focusPoint,select,pullBack,land,look,walked},reduce)
 if(window.__WHU_VERIFY__){
  const samples=[]
  probe=window.campusProbe={
   samples,shaderErrors,bench:{},
   get athletes(){return sports?.state()},
   get transition(){return district.door.progress},
   submit(){
    if(!this.recording)return
    const {x,y,z}=camera.position
    samples.push([performance.now(),y-walker.sample(x,z,false),renderer.info.render.triangles,renderer.info.render.calls,+district.door.progress.toFixed(2),document.body.dataset.view])
   },
   get settled(){return ready&&!tween&&!waiting&&!dirty&&!trail.running&&$('loadingArea').hidden},
   get stopped(){return this.settled&&!controls.velocity.lengthSq()&&!walker.settling},
   get current(){return {id:places[current].id,mode,pose:pose(),offTrail,code:currentView().split('#')[1]}},
   get support(){
    const {x,y,z}=camera.position
    return y-walker.sample(x,z,false)
   },
   get free(){
    const {x,z}=camera.position
    return Number.isFinite(walker.sample(x,z))
   }
  }
 }
 bind()
 bindDesktop({quality:document.body.dataset.quality,currentView,go:goToCode,notify:notice,
  pause:()=>{trail.pause();controls.stop();orbit(false)}})
 addPins();restore(true);refreshShadow()
 draw()
 ready=true;progress(100)
 document.body.dataset.ready='true'
 requestAnimationFrame(frame)
 requestAnimationFrame(()=>{
  $('boot').classList.add('hidden');$('boot').setAttribute('aria-hidden','true')
  if(baseReady&&!district.inside)stream.select(places[current])
 })
}
setup().catch(error=>{
 console.error(error)
 $('boot').querySelector('span').innerHTML='三维场景载入失败，请使用支持 WebGL 2 的浏览器<br><a href="">重新载入</a>　<a href="./preview.png">查看校园图片</a>'
})
