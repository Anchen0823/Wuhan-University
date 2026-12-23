import * as T from 'three'
import {leafMaterial,prng} from './leaves.js'

// Unit-height hierarchies for the information campus. Positions, trunk
// rotations and heights stay in the same planting table as the Blender model.
const V=(x,y,z)=>new T.Vector3(x,y,z)
const up=V(0,1,0),golden=2.399963,newGrowth=[
 [0x6d8845,0x50623b],[0x496742,0x435842],null,[0x6e873c,0x644535],
 [0x709659,0x8d563c],[0x8eac53,0x5b613e],[0x61803b,0x36523c],[0x809342,0x684328]
]
function tree(k,v,lite){
 const r=prng(17997+117*k+873*v)
 const conifer=k===1||k===4,willow=k===5,deciduous=k===7||k===3
 const phase=r(0,6.283)
 const [spring,autumn]=newGrowth[k].map(h=>new T.Color(h))
 const bark=new T.Color(k===3?0x91877a:k===7?0x787160:k===4?0x684836:0x766454)
 const vertex=[],index=[],normals=[],color=[],other=[],uv=[],growth=[]
 const shift=(p,angle,d,y)=>p.clone().add(V(d*Math.cos(angle),y,d*Math.sin(angle)))
 const add=(p,n,s,t,i,c,w,light,twig,rank)=>{
  vertex.push(p.x,p.y,p.z)
  normals.push(n.x,n.y,n.z)
  color.push(c.r*light,c.g*light,c.b*light)
  other.push(w.r*light,w.g*light,w.b*light)
  uv.push(((i%4)+.022+.956*s)/4,((i>>2)+.022+.956*t)/2)
  growth.push(twig,rank)
 }
 function limb(a,b,start,end,n=5){
  const axis=b.clone().sub(a).normalize()
  const u=axis.clone().cross(Math.abs(axis.y)>.97?V(1,0,0):up).normalize()
  const q=axis.clone().cross(u)
  const first=vertex.length/3
  const col=r(.86,1.05)
  for(let j=0;j<=n;j++){
   const angle=j*Math.PI*2/n
   const normal=u.clone().multiplyScalar(Math.cos(angle)).addScaledVector(q,Math.sin(angle))
   const rad=r(.955,1.05)
   add(a.clone().addScaledVector(normal,start*rad),normal,j/n,1,7,bark,bark,col*.9,0,.4)
   add(b.clone().addScaledVector(normal,end*rad),normal,j/n,0,7,bark,bark,col,0,.4)
   if(j<n){
    const h=first+j*2
    index.push(h,h+2,h+3,h,h+3,h+1)
   }
  }
 }
 const centre=V(0,.568,0)
 function shoot(a,b,width,roll,shade=1,whip=false){
  const stem=b.clone().sub(a).normalize()
  const sideways=stem.clone().cross(Math.abs(stem.y)>.95?V(.7,0,.7):up).normalize()
  sideways.applyAxisAngle(stem,roll)
  const v=vertex.length/3
  const direction=a.clone().lerp(b,.66).sub(centre)
  const exposed=T.MathUtils.clamp(direction.length()/.369,.34,1.)
  const height=T.MathUtils.clamp(b.y-.29,0,.67)
  const light=shade*(.24+.63*exposed+.51*height)*r(.6,1.12)
  direction.y+=.13
  direction.normalize()
  const i=whip?6:conifer?Math.floor(r(4,6)):Math.floor(r(0,4))
  const rank=deciduous&&r()<(k===3?.84:.94)?0:r(.02,1)
  for(let j=0;j<4;j++){
   const d=j>=2?1:0,sign=j===1||j===2?1:-1
   const p=(d?b:a).clone().addScaledVector(sideways,width*.5*sign)
   const n=direction.clone().addScaledVector(sideways,.27*sign).addScaledVector(stem,d*.2).normalize()
   add(p,n,sign>0?1:0,1-d,i,spring,autumn,light*(d?1:.53),1,rank)
  }
  index.push(v,v+1,v+2,v+2,v+3,v)
 }
 const width=(conifer?.0135:willow?.0198:deciduous?.016:.0176)*r(.86,1.07)
 const root=V(0,-.028,0)
 for(let j=0;j<7;j++){
  const a=phase+j*.8976
  limb(shift(root,a,width*.45,.094),shift(root,a,r(.031,.058),.028),width*.68,width*.21,5)
 }
 const history=[root]
 const top=conifer?.974:willow?.596:.724
 const bend=conifer?.008:.031
 for(let j=1;j<=9;j++){
  const f=j/9
  const p=V(bend*f*Math.sin(phase+f*3.81),top*f,bend*f*Math.cos(phase+f*2.64))
  const start=width*(1-.089*(j-1))*(j===1?1.39:1.05)
  limb(history.at(-1),p,start,width*(1-.089*j),j<5?9:6)
  history.push(p)
 }
 if(conifer){
  const levels=k===4?36:29
  for(let j=0;j<levels;j++){
   const f=j/(levels-1),a=phase+j*golden
   const start=history[Math.ceil(2+6.7*f)].clone()
   start.y=.236+f*.72
   const rad=(k===4?.19:.216)*(1-.83*f)*r(.72,1.21)
   const b=shift(start,a,rad*.56,r(-.011,.04))
   const tip=shift(b,a,rad*.386,.032)
   limb(start,b,.0059-.0031*f,.0023)
   limb(b,tip,.0026,.0009,4)
   const n=lite?5:9
   for(let s=0;s<n;s++){
    const p=start.clone().lerp(tip,.25+.71*s/n)
    const d=a+(s%2?1:-1)*r(.24,1.23)
    const size=(.098-.045*f)*r(.77,1.37)
    shoot(p,shift(p,d,size,r(.025,.08)),size*1.26,r(-1.4,1.4))
   }
  }
 }else{
  const count=willow?12:14
  for(let j=0;j<count;j++){
   const t=j/(count-1)
   const a=phase+golden*j+r(-.4,.4)
   const root=history[Math.floor((willow?3:4)+t*5)]
   const d=(willow?.178:.186)*(1-.49*t)*r(.84,1.086)
   const elbow=shift(root,a,d*.57,r(.044,.103))
   const shoulder=shift(elbow,a+r(-.28,.26),d*.57,r(.031,.105))
   limb(root,elbow,width*.605,width*.433,6)
   limb(elbow,shoulder,width*.449,.0048)
   const twigs=lite?4:6
   for(let m=0;m<twigs;m++){
    const b=a+(m/(twigs-1)-.5)*2.7+r(-.3,.3)
    const base=elbow.clone().lerp(shoulder,r(.37,1.))
    const tip=shift(base,b,r(.078,.157)*(1-.43*t),r(.018,.117)-.04*t)
    limb(base,tip,.0046,.0019,4)
    const pairs=lite?2:3
    for(let e=0;e<pairs;e++){
     const c=b+(e-1)*.79+r(-.4,.4)
     const end=shift(tip,c,r(.018,.078),r(.006,.058)-t*.019)
     limb(tip,end,.0021,.00064,3)
     if(willow){
      shoot(tip,shift(end,c,.066,.045),.15,r(-1.5,1.5))
      const tail=shift(end,c,r(.016,.068),-Math.min(end.y-.09,r(.234,.533)))
      shoot(end,tail,r(.068,.181),r(0,6.28),1,true)
      if(!lite)shoot(end,shift(tail,c+.77,.044,.056),r(.068,.153),r(0,6.28),.85,true)
     }else{
      const u=r(.087,.167)*(lite?1.23:1)
      shoot(tip,shift(end,c,u*.46,r(.022,.116)),u*1.39,r(-1.42,1.42))
      shoot(end,shift(end,c+r(-1.47,1.47),u,r(-.071,.089)),u*1.243,r(-1.52,1.52),.96)
      if(!lite&&m%2)shoot(base,shift(tip,b-.86,.081,-.061),u*1.23,r(-1.6,1.6),.74)
     }
    }
   }
  }
 }
 const g=new T.BufferGeometry()
 for(const [name,data,n] of [['normal',normals,3],['color',color,3],['leafWinter',other,3],['uv',uv,2],
    ['growth',growth,2],['position',vertex,3]]){
  g.setAttribute(name,new T.Float32BufferAttribute(data,n))
 }
 g.setIndex(index)
 g.computeBoundingSphere()
 g.computeBoundingBox()
 return g
}

export function forest(scene,range,lite){
 let atlas
 const trees=new Map()
 return async(prototypes,rows,nextFrame)=>{
  const batches=new Map(),core=prototypes.has('Grove_0_0')
  for(const [i,[x,y,z,h,k,v]] of rows.entries()){
   const id='Grove_'+k+'_'+v
   const obj=prototypes.get(id)
   const close=x> -1140&&x< -237&&y> -1360&&y< -816&&k!==2
   // The map supplies all planting coordinates, even if a distant district
   // with an old tree prototype is never loaded during a walk.
   if(close?!core:!obj)continue
   const span=close?98:k>=4?90:k===3?122:340
   const cell=Math.floor(x/span)+256*Math.floor(y/span)
   const species=close?'Tree_'+k+'_'+(v%2):id
   const key=species+'/'+cell
   if(!batches.has(key)){
    if(close){
     if(!atlas){
      if(nextFrame)await nextFrame()
      atlas=leafMaterial(lite)
     }
     if(!trees.has(species)){
      if(nextFrame)await nextFrame()
      trees.set(species,tree(k,v%2,lite))
     }
    }
    const source=close?{geometry:trees.get(species),material:atlas}:obj
    batches.set(key,{species,source,close,matrices:[]})
   }
   const m=new T.Matrix4().makeRotationY(i*2.39996)
   m.scale(V(h,h,h));m.setPosition(x,z,-y)
   batches.get(key).matrices.push(close?m:m.multiply(obj.matrixWorld))
  }
  if(nextFrame)await nextFrame()
  for(const {species,source,matrices,close} of batches.values()){
   const mesh=new T.InstancedMesh(source.geometry,source.material,matrices.length)
   if(close)mesh.customDepthMaterial=atlas.depthPass
   mesh.name=species
   matrices.forEach((m,i)=>mesh.setMatrixAt(i,m))
   mesh.computeBoundingSphere()
   mesh.castShadow=mesh.receiveShadow=true
   range.add(mesh,close?292:365)
   scene.add(mesh)
  }
  return atlas
 }
}
