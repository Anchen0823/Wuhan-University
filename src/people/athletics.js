import * as T from 'three'
import {session,locate} from './session.js'
import {teams} from './batch.js'

// Map the seams onto a unit sphere in object space. The same texture
// works across the pole and longitude seam and spins with the ball.
function shell(football){
 const geometry=new T.SphereGeometry(1,24,16)
 const material=new T.MeshStandardMaterial({roughness:.72,map:pattern(football)})
 return {geometry,material}
}
function pattern(football){
 const w=512,h=w/2,bytes=new Uint8Array(w*h*4)
 const panels=[]
 for(const s of [-1,1]){
  panels.push(new T.Vector3(0,s,0))
  for(let j=0;j<5;j++){
   const a=Math.PI*(j*.4+(s>0?.2:0))
   panels.push(new T.Vector3(2*Math.cos(a),s,2*Math.sin(a)).normalize())
  }
 }
 const v=new T.Vector3()
 for(let j=0;j<h;j++){
  const a=Math.PI*(1-(j+.5)/h),y=Math.cos(a)
  for(let i=0;i<w;i++){
   const b=2*Math.PI*(i+.5)/w,x=-Math.cos(b)*Math.sin(a),z=Math.sin(b)*Math.sin(a)
   const k=(i+j*w)*4
   let dark
   if(football){
    v.set(x,y,z)
    let first=0,second=0
    for(const p of panels){
     const d=p.dot(v)
     if(d>=first){second=first;first=d}
     else second=Math.max(second,d)
    }
    dark=first>.922||first-second<.017
   }else{
    dark=Math.min(Math.abs(x),Math.abs(z),Math.abs(Math.abs(y)-.38-.326*x*x))<.024
   }
   const grain=(i*31+j*59+(i*j)%17)%12
   bytes[k]=(dark?34:football?230:188)+grain
   bytes[k+1]=(dark?32:football?228:81)+grain
   bytes[k+2]=(dark?30:football?219:37)+grain
   bytes[k+3]=255
  }
 }
 const tex=new T.DataTexture(bytes,w,h)
 tex.colorSpace=T.SRGBColorSpace
 tex.wrapS=T.RepeatWrapping
 tex.minFilter=T.LinearMipmapLinearFilter;tex.magFilter=T.LinearFilter
 tex.generateMipmaps=true;tex.needsUpdate=true
 return tex
}
function equipment(group,centre){
 const {geometry,material}=shell(false)
 const basket=new T.InstancedMesh(geometry,material,4)
 basket.frustumCulled=false
 basket.instanceMatrix.setUsage(T.DynamicDrawUsage)
 basket.receiveShadow=true
 const soccer=shell(true)
 const ball=new T.Mesh(soccer.geometry,soccer.material)
 ball.receiveShadow=true
 ball.position.copy(centre).add(new T.Vector3(-.47,.112,2.06))
 ball.scale.setScalar(.111)
 group.add(ball,basket)
 const rotate=new T.Matrix4(),v=new T.Vector3(),size=new T.Vector3()
 return {
  begin(){basket.count=0},
  add(actor,t){
   v.copy(actor.ball).applyMatrix4(actor.matrix)
   rotate.makeRotationX(t*4.28+actor.phase).scale(size.setScalar(.122*actor.size)).setPosition(v)
   basket.setMatrixAt(basket.count++,rotate)
  },
  finish(){
   basket.visible=basket.count>0
   basket.instanceMatrix.needsUpdate=true
  }
 }
}

export function athletics(scene,legacy,lite,reduce,level,verify=false){
 const centre=new T.Vector3(-411,level,1107)
 const root=new T.Group(),sets=[]
 root.name='竹园操场 · 跑道与课间活动'
 root.visible=false
 scene.add(root)
 const box=new T.Box3(new T.Vector3(-460,level,1017),new T.Vector3(-362,level+2.23,1197))
 const clip=new T.Frustum(),view=new T.Matrix4()
 let elapsed=0,last=0,visible=0,season=0
 function draw(camera,winter,now=performance.now()){
  const close=box.distanceToPoint(camera.position)<(lite?85:122)&&camera.position.y<83
  legacy.visible=!close
  if(close){
   camera.updateMatrixWorld()
   clip.setFromProjectionMatrix(view.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse))
  }
  root.visible=close&&clip.intersectsBox(box)
  visible=0
  if(!root.visible){last=0;return}
  if(last&&!reduce)elapsed+=Math.min(.063,Math.max(0,(now-last)*.001))
  last=now
  season=winter?1:0
  if(!sets[season]){
   const group=new T.Group()
   const actors=session(!!winter)
   root.add(group)
   sets[season]={group,actors,rig:teams(group,actors,winter,lite),balls:winter?null:equipment(group,centre)}
  }
  for(const s of sets)if(s)s.group.visible=s===sets[season]
  const {actors,rig,balls}=sets[season]
  rig.begin()
  balls?.begin()
  for(const actor of actors){
   locate(actor,elapsed,centre,camera.position)
   if(!rig.add(actor,camera,clip,elapsed))continue
   visible++
   if(actor.kind==='ball')balls.add(actor,elapsed)
  }
  rig.finish()
  balls?.finish()
 }
 function state(){
  const a=sets[season]?.actors[0]
  return {visible,season,elapsed,reduce,lead:a?.matrix.elements.slice(12,15)}
 }
 function tick(now){
  return root.visible&&!reduce&&!document.hidden&&(verify||document.hasFocus())&&now-last>=(visible?(lite?32:16):126)
 }
 return {draw,tick,state}
}
