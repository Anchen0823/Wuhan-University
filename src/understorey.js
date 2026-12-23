import * as T from 'three'
import {prng} from './leaves.js'
import {world} from './c4/frame.js'
import beds from './planting.json' with {type:'json'}

const V=(x,y,z)=>new T.Vector3(x,y,z)
const turn=2*Math.PI
// Each shrub is a loose fan of double-sided sprays rooted in the bed. The
// leaf atlas, shadow cutout and dormant colours are shared with the trees.
function shoots(species,lite,r){
 const position=[],normal=[],uv=[],color=[],leafWinter=[],growth=[],ix=[]
 const grass=species===2
 const detail=species>=3
 const conic=species===3,young=species===4,copper=species===5,bamboo=species===6
 const count=detail?Math.round((conic?338:young?214:copper?477:293)*(lite?.52:1)):grass?(lite?11:21):lite?33:64
 const green=new T.Color([0x688143,0x4b683d,0x788544,0x355837,0x5a803e,0x833e24,0x445e2d][species])
 const winter=new T.Color([0x526141,0x374d39,0x80734d,0x284930,0x334630,0x7a3823,0x3c532a][species])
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
  if(detail){
   const t=r(),tree=young||copper
   const w=conic?.68*Math.pow(1.-t,.61):tree?.724*Math.sqrt(1-(2*t-1)**2):.78
   const radius=w*(.74+.32*d)
   const b=V(x*.135*d,t,z*.135*d)
   const tip=V(x*radius,t+(conic?.205:bamboo?-.147:.17)*r(.62,1.19),z*radius)
   if(bamboo){
    const h=r(.273,1.038)
    b.y=h
    b.x=x*radius*.4
    b.z=z*radius*.4
    tip.y=b.y-r(.063,.314)
   }
   const n=V(x,conic?.32:.91,z)
   const side=V(z,0,-x).applyAxisAngle(tip.clone().sub(b).normalize(),r(-1.13,1.13))
   const tile=bamboo?6:conic?Math.floor(r(4,6)):Math.floor(r(0,4))
   const breadth=(conic?.138:bamboo?.162:.196)*r(.54,1.24)*(lite?1.173:1)
   const winter=young&&r()<.617?0:r()<(conic?.34:.166)?.993:r(.16,.77)
   const light=r(.59,1.31)*(.603+.467*t)
   const k=position.length/3
   for(const s of [-1,1]){
    const nn=n.clone().addScaledVector(side,.39*s)
    vertex(b.clone().addScaledVector(side,s*breadth*.68),nn.clone(),.5+.5*s,1,tile,.337*light,winter)
    vertex(tip.clone().addScaledVector(side,s*breadth),nn,.5+.5*s,0,tile,light,winter)
   }
   ix.push(k,k+2,k+3,k,k+3,k+1)
   continue
  }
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
 const plants=[0,1,2,3,4,5,6].map(i=>shoots(i,lite,r))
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
 for(const [x,y,z,k,h,w] of beds){
  plant(x,y,k,h,w,z-ground(x,-y))
  if(k===1)for(let j=0;j<5;j++){
   const a=j*2.4
   plant(x+.325*w*Math.sin(a),y+.321*w*Math.cos(a),j%2,h*r(.56,.88),w*r(.39,.59))
  }
 }
 // Clumps follow the actual graded hill. Keep the flight and both
 // approaches open instead of blanketing the whole ground with grass.
 for(let i=0;i<(lite?601:1329);i++){
  const a=i*2.39996,d=r(3.08,10.06)
  const x=-612+d*Math.sin(a),y=-1169+d*Math.cos(a)
  const side=Math.cos(.55)*(x+612)+Math.sin(.55)*(y+1169)
  if(Math.abs(side)<1.31&&y<-1169||y< -1176&&x> -607)continue
  const h=r(.087,.293)
  plant(x,y,i%6?2:0,h,h*1.38)
 }
 for(let j=0;j<382;j++){
  const x=r(-603.8,-588.5),y=r(-1121,-1110)
  const u=x+595
  if(Math.abs(y+1116-(.54+.666*u+.329*Math.sin(.64*u)))<1.17||
     Math.hypot(x+592.2,y+1114.97)<1.9)continue
  const h=r(.086,.236)
  plant(x,y,2,h,h*1.6)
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
