import * as T from 'three'
const {clamp,degToRad}=T.MathUtils
const turn=2*Math.PI
const moveKeys=new Set(['w','a','s','d','q','e','+','=','-','_'])
const midpoint=([a,b])=>({x:(a.x+b.x)/2,y:(a.y+b.y)/2})
const distance=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)

// Map drags translate the pivot and eye together. On foot the pivot is
// a direction only. Use relative motion so the cursor can turn indefinitely.
export class CampusControls{
 constructor(camera,stage,index,callbacks,reduce){
  this.camera=camera
  this.stage=stage
  this.index=index
  this.callbacks=callbacks
  this.reduce=reduce
  this.target=new T.Vector3()
  this.autoRotate=false
  this.keys=new Set()
  this.stick=new T.Vector2()
  this.velocity=new T.Vector3()
  this.sprint=false
  this.cursorFree=false
  this.pointers=new Map()
  this.maxDistance=7850
  this.minDistance=4
  this.bind()
 }
 get eye(){return this.camera.position}
 get locked(){return document.pointerLockElement===this.canvas}
 setWalk(walker){
  if(this.walk===walker)return
  this.walk?.reset()
  this.walk=walker
  this.velocity.set(0,0,0)
  this.pointers.clear()
  this.stick.set(0,0)
  this.moved=false
  this.mouseReady=false
  if(!walker)this.releaseMouse()
  else this.cursorFree=false
 }
 releaseMouse(){
  if(this.locked)document.exitPointerLock()
  this.mouseReady=false
 }
 captureMouse(){
  this.cursorFree=false
  if(this.locked||!this.canvas.requestPointerLock)return
  // Embedded runtimes can decline capture. Hover look remains usable.
  try{this.canvas.requestPointerLock()?.catch(()=>{this.mouseReady=false})}catch{}
 }
 get radius(){return this.eye.distanceTo(this.target)}
 getAzimuthalAngle(){return Math.atan2(this.eye.x-this.target.x,this.eye.z-this.target.z)}
 height(p){
  const h=this.index.floorAt(p.x,p.z)
  return Number.isFinite(h)?h:this.index.ground(p.x,p.z)
 }
 sync(){
  this.camera.lookAt(this.target)
  this.camera.updateMatrixWorld()
  this.callbacks.change()
 }
 stop(release=true){
  if(release)this.releaseMouse()
  this.velocity.set(0,0,0)
  this.sprint=false
  this.walk?.reset()
  this.zoom=null
  this.keys.clear()
  this.stick.set(0,0)
  this.pointers.clear()
  this.cancelTap()
 }
 interrupt(){
  this.zoom=null
  this.callbacks.interrupt()
 }
 cancelTap(){
  clearTimeout(this.tap?.timer)
  this.tap=null
 }
 constrain(){
  // Keep the focus inside the modeled area even after a long drag.
  const t=this.target
  const dx=clamp(t.x,-1799,1439)-t.x,dz=clamp(t.z,-2249,1589)-t.z
  this.eye.x+=dx;this.eye.z+=dz;t.x+=dx;t.z+=dz
  t.y=clamp(t.y,this.height(t)+.12,145)
  this.eye.y=Math.max(this.eye.y,this.height(this.eye)+.86)
  const offset=this.eye.clone().sub(t)
  if(offset.length()<this.minDistance||offset.length()>this.maxDistance){
   if(offset.lengthSq()<1e-6)offset.set(0,1,1)
   this.eye.copy(t).add(offset.clampLength(this.minDistance,this.maxDistance))
   this.eye.y=Math.max(this.eye.y,this.height(this.eye)+.86)
  }
 }
 translate(delta,dt=.016){
  if(this.walk){
   if(this.walk.move(this.eye,this.target,delta,dt)){
    this.callbacks.walked?.()
    this.sync()
   }
   return
  }
  const old=this.height(this.target)
  this.target.add(delta);this.eye.add(delta)
  // Follow slow elevation changes without raising a distant overview.
  const slope=(this.height(this.target)-old)*clamp(1-this.radius/620,0,1)
  this.target.y+=slope;this.eye.y+=slope
  this.constrain()
  this.sync()
 }
 turn(horizontal,vertical=0){
  if(this.walk){
   const look=new T.Spherical().setFromVector3(this.target.clone().sub(this.eye))
   // Use a short focus distance, so even a look at the ground shares a valid pose.
   look.radius=Math.min(16,look.radius)
   look.theta+=horizontal
   look.phi=clamp(look.phi+vertical,.095,Math.PI-.095)
   this.target.setFromSpherical(look).add(this.eye)
   this.sync()
   return
  }
  const s=new T.Spherical().setFromVector3(this.eye.clone().sub(this.target))
  s.theta+=horizontal
  const eyeFloor=this.height(this.eye)+.86
  const limit=Math.acos(clamp((eyeFloor-this.target.y)/Math.max(s.radius,4),-.5,.999))
  s.phi=clamp(s.phi+vertical,.018,Math.max(.018,limit))
  this.eye.setFromSpherical(s).add(this.target)
  this.constrain()
  this.sync()
 }
 offset(x,y){
  const theta=this.getAzimuthalAngle()
  return new T.Vector3(x*Math.cos(theta)+y*Math.sin(theta),0,-x*Math.sin(theta)+y*Math.cos(theta))
 }
 ray(x,y){
  return new T.Vector3(x*2/innerWidth-1,1-y*2/innerHeight,.5)
   .unproject(this.camera).sub(this.eye).normalize()
 }
 drag(a,b){
  if(this.walk){
   const rate=14/Math.max(420,innerHeight)
   this.translate(this.offset((a.x-b.x)*rate,(a.y-b.y)*rate))
   return
  }
  // In a map view, keep the grabbed point on the plane under the pointer.
  // At the horizon that intersection goes to infinity, so use a local stride.
  const height=this.eye.y-this.target.y
  const scale=2*this.radius*Math.tan(degToRad(this.camera.fov*.5))/innerHeight
  const dx=a.x-b.x,dy=a.y-b.y
  const move=this.offset(dx*scale,dy*scale)
  if(height>0){
   const ra=this.ray(a.x,a.y),rb=this.ray(b.x,b.y)
   const tilt=Math.min(-ra.y,-rb.y)
   if(tilt>.13){
    const ground=ra.multiplyScalar(-height/ra.y).sub(rb.multiplyScalar(-height/rb.y))
    ground.y=0
    ground.clampLength(0,move.length()*4)
    move.lerp(ground,clamp((tilt-.13)/.17,0,1))
   }
  }
  this.translate(move)
 }
 anchor(x,y){
  // Raycast once per wheel burst, then scale the entire view about the hit.
  // Limiting depth avoids pulling a foreground building in front of the eye.
  const point=this.index.pick(x,y)?.point
  if(!point)return this.target.clone()
  const ray=point.clone().sub(this.eye)
  return this.eye.clone().add(ray.clampLength(0,this.radius*1.8))
 }
 scale(factor,pivot){
  if(this.walk){
   const limit=Math.min(98,Math.max(75,52*Math.max(1,1.24/this.camera.aspect)**.687+7))
   const fov=this.camera.fov*factor
   if(factor>1&&fov>limit){
    this.zoom=null
    this.keys.clear()
    this.callbacks.pullBack()
    return
   }
   this.camera.fov=clamp(fov,20,limit)
   this.camera.updateProjectionMatrix()
   this.callbacks.change()
   return
  }
  const radius=this.radius
  factor=clamp(radius*factor,this.minDistance,this.maxDistance)/radius
  if(Math.abs(1-factor)<1e-7)return
  this.eye.lerp(pivot,1-factor)
  this.target.lerp(pivot,1-factor)
  // In a low upward-facing view a zoom out should not dive below the ground.
  const rise=Math.max(0,this.height(this.eye)+.86-this.eye.y)
  this.eye.y+=rise;this.target.y+=rise
  this.constrain()
  this.sync()
 }
 zoomBy(factor,pos){
  const old=this.zoom
  this.callbacks.interrupt()
  this.cancelTap()
  const same=old&&(!pos&&!old.pos||pos&&old.pos&&distance(pos,old.pos)<36)
  const pivot=same?old.pivot:pos&&!this.walk?this.anchor(pos.x,pos.y):this.target.clone()
  const delta=clamp(Math.log(factor)+(same?old.delta:0),-1.5,1.5)
  if(this.reduce)this.scale(Math.exp(delta),pivot)
  else this.zoom={delta,pivot,pos}
 }
 key(e){
  const k=e.key.toLowerCase()
  if(k==='shift'){this.sprint=true;return false}
  if(!moveKeys.has(k))return false
  e.preventDefault()
  if(!e.repeat){
   this.interrupt()
   if(this.walk&&'wasd'.includes(k)){
    this.sprint=e.shiftKey
    this.callbacks.land?.()
   }
   this.keys.add(k)
   if(!this.walk)this.step(.018)
  }
  return true
 }
 step(dt){
  if(this.zoom){
   const dz=Math.abs(this.zoom.delta)<.001?this.zoom.delta:this.zoom.delta*(1-Math.exp(-23*dt))
   this.scale(Math.exp(dz),this.zoom.pivot)
   if(!this.zoom)return
   this.zoom.delta-=dz
   if(Math.abs(this.zoom.delta)<1e-6)this.zoom=null
  }
  if(this.autoRotate)this.turn(-turn*.0105*dt)
  if(this.keys.size||this.walk&&(this.stick.lengthSq()||this.velocity.lengthSq()||this.walk.settling)){
   const down=k=>Number(this.keys.has(k))
   const dx=down('d')-down('a'),dy=down('s')-down('w')
   const rotation=down('q')-down('e')
   const zoom=down('-')+down('_')-down('+')-down('=')
   if(this.walk){
    const wish=this.offset(dx+this.stick.x,dy+this.stick.y).clampLength(0,1)
    const speed=(this.sprint?3.62:1.54)*(dy>0 ? .78 : 1)
    const alpha=this.reduce?1:1-Math.exp(-(wish.lengthSq()?13:21)*dt)
    this.velocity.lerp(wish.multiplyScalar(speed),alpha)
    if(this.velocity.lengthSq()<.00005)this.velocity.set(0,0,0)
    if(this.velocity.lengthSq()||this.walk.settling)this.translate(this.velocity.clone().multiplyScalar(dt),dt)
   }else if(dx||dy){
    const stride=clamp(this.radius*.5,3,975)*dt
    this.translate(this.offset(dx,dy).setLength(stride))
   }
   if(rotation)this.turn(rotation*dt*1.13)
   if(zoom)this.scale(Math.exp(zoom*dt*1.28),this.target)
  }
 }
 tapAt(pos){
  if(this.walk)return
  if(this.tap&&distance(pos,this.tap)<22){
   this.cancelTap()
   this.callbacks.focus(this.index.pick(pos.x,pos.y))
   return
  }
  this.cancelTap()
  this.tap={...pos,timer:setTimeout(()=>{
   this.tap=null
   this.callbacks.select(this.index.pick(pos.x,pos.y))
  },265)}
 }
 bind(){
  const root=this.stage,canvas=root.querySelector('canvas')
  this.canvas=canvas
  const point=e=>({x:e.clientX,y:e.clientY})
  const cursor=e=>canvas.classList.toggle('pan',!(e?.shiftKey||e?.ctrlKey||e?.metaKey))
  cursor()
  window.addEventListener('keydown',cursor)
  window.addEventListener('keyup',e=>{
   cursor(e)
   const k=e.key.toLowerCase()
   this.keys.delete(k)
   if(k==='shift')this.sprint=false
   // Shift may be released before the plus or minus key.
   if(k==='+'||k==='='){this.keys.delete('+');this.keys.delete('=')}
   if(k==='-'||k==='_'){this.keys.delete('-');this.keys.delete('_')}
  })
  window.addEventListener('blur',()=>{this.stop();cursor()})
  document.addEventListener('visibilitychange',()=>{if(document.hidden)this.stop()})
  document.addEventListener('pointerlockchange',()=>{
   document.body.classList.toggle('looking',this.locked)
   this.mouseReady=false
   if(!this.locked){
    this.cursorFree=true
    this.stop(false)
   }
  })
  canvas.addEventListener('pointerenter',e=>{
   if(e.pointerType==='mouse'&&this.walk&&!e.buttons)this.mouseReady=true
  })
  canvas.addEventListener('pointerleave',()=>{this.mouseReady=false})
  canvas.addEventListener('mousemove',e=>{
   if(!this.walk||this.cursorFree||this.autoRotate||document.hidden||document.querySelector('dialog[open]'))return
   if(e.buttons||(!this.locked&&!this.mouseReady)){
    this.mouseReady=true
    return
   }
   const dx=e.movementX,dy=e.movementY
   if(!(dx||dy)||!Number.isFinite(dx+dy)||Math.abs(dx)+Math.abs(dy)>1600)return
   const sens=.00235*clamp(this.camera.fov/52,.5,1.35)
   if(!this.callbacks.look?.(-dx*sens,dy*sens)){
    this.callbacks.interrupt()
    this.turn(-dx*sens,dy*sens)
   }
  })
  root.addEventListener('pointerdown',e=>{
   // Do not capture the secondary mouse button. Edge may use it for gestures.
   if(e.button!==0&&e.button!==1)return
   if(this.walk&&e.pointerType==='mouse'){
    if(e.button===0&&e.target===canvas){
     e.preventDefault()
     this.captureMouse()
    }
    return
   }
   if(e.button===1)e.preventDefault()
   if(e.pointerType==='mouse')cursor(e)
   const first=this.pointers.size===0
   if(first){
    this.moved=false
    this.origin=point(e)
    this.gesture=e.button===1?'zoom':e.pointerType==='touch'||e.shiftKey||e.ctrlKey||e.metaKey?'turn':'drag'
   }else{
    this.moved=true
    this.cancelTap()
   }
   this.interrupt()
   this.pointers.set(e.pointerId,point(e))
   e.target.setPointerCapture(e.pointerId)
  })
  root.addEventListener('pointermove',e=>{
   if(this.walk&&e.pointerType==='mouse')return
   const prev=this.pointers.get(e.pointerId)
   if(!prev)return
   const next=point(e)
   if(!this.moved&&distance(next,this.origin)<(e.pointerType==='touch'?7:4))return
   this.moved=true;this.cancelTap()
   const before=[...this.pointers.values()]
   this.pointers.set(e.pointerId,next)
   if(before.length===2){
    const after=[...this.pointers.values()]
    this.drag(midpoint(before),midpoint(after))
    const scale=distance(...before)/Math.max(1,distance(...after))
    this.scale(clamp(scale,.66,1.5),this.target)
   }else if(before.length===1){
    if(this.gesture==='zoom')this.scale(Math.exp((next.y-prev.y)*.005),this.target)
    else if(this.gesture==='drag')this.drag(prev,next)
    else{
     const rate=turn/Math.max(520,innerHeight)*.76
     this.turn((prev.x-next.x)*rate,(this.walk?next.y-prev.y:prev.y-next.y)*rate)
    }
   }
  })
  const release=e=>{
   if(!this.pointers.delete(e.pointerId))return
   if(e.type==='pointerup'&&e.button===0&&!this.moved&&!this.pointers.size&&e.target===canvas){
    this.tapAt(point(e))
   }
   if(e.pointerType==='mouse')cursor(e)
  }
  for(const type of ['pointerup','pointercancel','lostpointercapture'])root.addEventListener(type,release)
  root.addEventListener('click',e=>{
   if(this.moved&&e.detail>0){e.preventDefault();e.stopImmediatePropagation()}
  },true)
  root.addEventListener('wheel',e=>{
   e.preventDefault()
   const pixels=e.deltaY*(e.deltaMode===1?16:e.deltaMode===2?innerHeight:1)
   if(pixels)this.zoomBy(Math.exp(clamp(pixels*(e.ctrlKey ? .007 : .00165),-.6,.6)),point(e))
  },{passive:false})
 }
}
