import * as T from 'three'
import {prng} from './leaves.js'
import {world} from './c4/frame.js'

const V=(x,y,z)=>new T.Vector3(x,y,z)
const turn=2*Math.PI
// Each shrub is a loose fan of double-sided sprays rooted in the bed. The
// leaf atlas, shadow cutout and dormant colours are shared with the trees.
function shoots(species,lite,r){
 const position=[],normal=[],uv=[],color=[],leafWinter=[],growth=[],ix=[]
 const grass=species===2
 const count=grass?(lite?11:21):lite?33:64
 const green=new T.Color([0x688143,0x4b683d,0x788544][species])
 const winter=new T.Color([0x526141,0x374d39,0x80734d][species])
 function vertex(p,n,u,v,tile,light,rank){
  position.push(...p.toArray())
  normal.push(...n.normalize().toArray())
  uv.push((tile%4+.024+.952*u)/4,((tile>>2)+.024+.952*v)/2)
  color.push(green.r*light,green.g*light,green.b*light)
  leafWinter.push(winter.r*light,winter.g*light,winter.b*light)
  growth.push(1,rank)
 }
 for(let i=0;i<count;i++){
  const a=i*2.39996+r(-.4,.4),d=Math.sqrt(r())
  const x=Math.sin(a),z=Math.cos(a)
  const tip=V(x*d*.64,1.19-.48*d*d+r(-.13,.14),z*d*.64)
  const b=V(x*d*.27,r(-.09,.19),z*d*.27)
  const lateral=V(z,0,-x).applyAxisAngle(tip.clone().sub(b).normalize(),r(-1.23,1.23))
  const light=r(.68,1.31)*(species===1?.83:1)
  const h=r(.23,.427)*(lite?1.17:1)
  const tile=Math.floor(r(0,4))
  const rank=r()<.28 ? .991 : r(.22,.82)
  const v=position.length/3
  if(grass){
   const mid=b.clone().lerp(tip,.58);mid.y+=.28
   const e=V(x,.68,z)
   for(const [k,p] of [b,mid,tip].entries()){
    const width=[.036,.045,.003][k]
    for(const s of [-1,1])vertex(p.clone().addScaledVector(lateral,s*width),e.clone(),.47+s*.042,1-k/2,7,light*(.25+k*.51),rank)
   }
   ix.push(v,v+1,v+2,v+2,v+1,v+3,v+2,v+3,v+4,v+4,v+3,v+5)
  }else{
   for(const s of [-1,1]){
    const n=V(x*d,.31,z*d).addScaledVector(lateral,.2*s)
    vertex(b.clone().addScaledVector(lateral,h*s*.86),n.clone(),(1+s)/2,1,tile,.23*light,rank)
    n.y+=.68
    vertex(tip.clone().addScaledVector(lateral,h*s),n,(1+s)/2,0,tile,light,rank)
   }
   ix.push(v,v+2,v+3,v,v+3,v+1)
  }
 }
 const g=new T.BufferGeometry()
 for(const [name,data,n] of [['normal',normal,3],['color',color,3],['leafWinter',leafWinter,3],
    ['uv',uv,2],['growth',growth,2],['position',position,3]])g.setAttribute(name,new T.Float32BufferAttribute(data,n))
 g.setIndex(ix)
 return g
}

export function understorey(scene,range,lite,atlas,ground){
 const r=prng(105894),batches=new Map()
 const plants=[0,1,2].map(i=>shoots(i,lite,r))
 function plant(x,y,kind,h,spread=h,offset=0){
  const z=ground(x,-y)
  const key=kind+'/'+Math.floor(x/83)+'/'+Math.floor(y/83)
  if(!batches.has(key))batches.set(key,{kind,matrices:[]})
  const m=new T.Matrix4().makeRotationY(r(0,turn))
  m.scale(V(spread,h,spread*r(.72,1.14)))
  m.setPosition(x,z+offset-.034,-y)
  batches.get(key).matrices.push(m)
 }
 function strip(x1,y1,x2,y2,height,width,kind){
  const n=Math.ceil(Math.hypot(x2-x1,y2-y1)/(height*.555))
  for(let i=0;i<n;i++){
   const t=(i+r(.11,.86))/n
   const x=x1+t*(x2-x1),y=y1+t*(y2-y1)
   const h=height*r(.84,1.07)*(.94+.092*Math.sin(i*.83))
   plant(x+r(-.112,.112),y+r(-.112,.112),kind,h,width*r(.82,1.21))
  }
 }
 function cover(x,y,u,v,n){
  for(let i=0;i<n;i++){
   const p=r(x,u),q=r(y,v),h=r(.087,.258)
   if(i%4||!lite)plant(p,q,2,h,h*1.25)
  }
 }
 // Narrow median visible from the court. Keep the stair landing clear.
 for(const x of [36.98,40.27]){
  for(const [a,b] of [[-48,-33],[-31,-20],[-18,1.3],[9,13]]){
   const p=world(V(x,a,0)),q=world(V(x,b,0))
   strip(p.x,-p.z,q.x,-q.z,.68,.834,x<38?0:1)
  }
 }
 // West approach, gym walk, south of 21, and the approach to the lake.
 for(const [x,u] of [[-978,-965],[-961,-946],[-944,-926]]){
  strip(x,-1101.13,u,-1101.65,.79,1.13,0)
  cover(x,-1102.81,u,-1100.33,91)
 }
 strip(-969.5,-1111.06,-956,-1113.88,.54,.81,1)
 strip(-955,-1113.9,-942,-1114.05,.61,.87,1)
 for(const [x,u] of [[-929,-924],[-921,-914],[-911,-902]]){
  strip(x,-1116.15,u,-1116.1,.63,.813,1)
  cover(x,-1116.75,u,-1114.1,68)
 }
 for(const [x,u] of [[-890,-879.6],[-876,-853.9],[-845.4,-838.6],[-832,-817.7],[-812,-801.7]]){
  const y=p=>-1089.64+(p+894.69)*.0104
  strip(x,y(x)+2.39,u,y(u)+2.39,.514,.717,0)
  strip(x,y(x)-2.56,u,y(u)-2.56,.72,.811,1)
  cover(x,y(x)-4.04,u,y(u)-1.948,139)
  cover(x,y(x)+1.92,u,y(u)+3.15,108)
 }
 strip(-786.86,-1142,-787.05,-1126,.76,.943,0)
 strip(-786.77,-1117,-786.97,-1107,.57,.876,1)
 cover(-787.59,-1145,-785.78,-1108,370)
 for(const [u,v] of [[-1144,-1136],[-1132,-1120],[-1117,-1106]]){
  strip(-734.34,u,-734.38,v,.6,.75,1)
  cover(-735.2,u,-734,v,115)
 }
 for(const [x,u] of [[-733,-723],[-713,-704],[-701,-679],[-662,-643]]){
  strip(x,-1106.17,u,-1106.21,.744,.89,0)
  if(x> -675)strip(x,-1096.38,u,-1096.39,.63,.86,1)
  cover(x,-1107.3,u,-1105.35,151)
 }
 for(let i=0;i<34;i++){
  plant(-562.75+i*.226,-1079.96+r(-.201,.18),i%3?1:0,r(.711,1.34),r(.93,1.32),1.221)
 }
 for(const {kind,matrices} of batches.values()){
  const mesh=new T.InstancedMesh(plants[kind],atlas,matrices.length)
  mesh.name='GroundCover'
  mesh.customDepthMaterial=atlas.depthPass
  matrices.forEach((m,i)=>mesh.setMatrixAt(i,m))
  mesh.computeBoundingSphere()
  mesh.castShadow=kind!==2
  mesh.receiveShadow=true
  range.add(mesh,kind===2?55:137,true)
  scene.add(mesh)
 }
}
