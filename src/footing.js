// Foot contacts are computed on the same dequantised GLB surfaces that the GPU
// draws. Terrain on its own is under the bridge, paving, stairs and bleachers.
import {Vector3} from 'three'

const bin=v=>Math.floor(v/3)
const key=(x,z)=>x+z*4096
const radius=.215
const empty=[]
const floors=new Set(['Paving','Stone','Bitumen','Granite','Track','Tread','Deck','Terrace','FootSlab'])
const solids=new Set([...floors,'Metalwork','Timber','Paint','Cladding','Showcase','Glazing','Glass','Brick','CarPaint','Terracotta'])
const buildings=/^(信息学部|星湖|竹园|西区|国软|测绘遥感|计算机学院|卓尔体育馆|振华楼|雷军科技楼)/

function store(table,item,x1,z1,x2,z2,margin=0){
 const u=bin(x2+margin),v=bin(z2+margin)
 for(let i=bin(x1-margin);i<=u;i++)for(let j=bin(z1-margin);j<=v;j++){
  const k=key(i,j)
  if(!table.has(k))table.set(k,[])
  table.get(k).push(item)
 }
}

// A projected triangle stores its inverse 2x2 basis and the plane's gradient.
// Vertical wall triangles keep only their longest horizontal edge and span.
export function footing(terrain){
 const surfaces=new Map(),walls=new Map()
 function segment(a,b,lo,hi,pad=0){
  const x=a.x,z=a.z,dx=b.x-x,dz=b.z-z,r=radius+pad
  const wall={x,z,dx,dz,k:1/Math.max(1e-9,dx*dx+dz*dz),lo,hi,r2:r*r}
  store(walls,wall,Math.min(x,b.x),Math.min(z,b.z),Math.max(x,b.x),Math.max(z,b.z),r)
 }
 function trunks(rows){
  for(const [x,y,z,h] of rows){
   if(x< -1120||x> -260||y< -1310||y> -840||h<3)continue
   const center={x,z:-y}
   segment(center,center,z-.15,z+2.5,Math.min(.29,h*.015))
  }
 }
 function* build(mesh){
  const name=mesh.name,kind=mesh.material.name
  if(name.startsWith('竹园操场')&&name.includes('课间'))return
  const water=kind==='Pond'
  if(!water&&(!buildings.test(name)||!solids.has(kind)))return
  const field=kind==='Track'&&name.startsWith('竹园操场')
  const floor=floors.has(kind)||kind==='Paint'&&name.includes('看台')||water
  const bridge=name.includes('九曲桥')||name.includes('博望亭')||name.includes('临水亭')||name.includes('驳岸')
  const maxLevel=bridge?16.22:name.startsWith('星湖路咖啡店')?16.84:
   name.startsWith('星湖石径')?16.22:name.startsWith('竹园操场')?15.63:Infinity
  const {index,attributes:{position}}=mesh.geometry
  const v=new Float32Array(position.count*3)
  const a=new Vector3(),b=new Vector3(),c=new Vector3()
  for(let i=0;i<position.count;i++){
   if(i&&!(i%12288))yield
   a.fromBufferAttribute(position,i).applyMatrix4(mesh.matrixWorld).toArray(v,3*i)
  }
  const ix=index?.array
  for(let i=0,n=ix?.length??position.count;i<n;i+=3){
   if(i&&!(i%12288))yield
   const ia=3*(ix?ix[i]:i),ib=3*(ix?ix[i+1]:i+1),ic=3*(ix?ix[i+2]:i+2)
   const lo=Math.min(v[ia+1],v[ib+1],v[ic+1])
   if(lo>23)continue
   a.fromArray(v,ia);b.fromArray(v,ib);c.fromArray(v,ic)
   const hi=Math.max(a.y,b.y,c.y)
   const ux=b.x-a.x,uz=b.z-a.z,uy=b.y-a.y
   const vx=c.x-a.x,vz=c.z-a.z,vy=c.y-a.y
   const det=ux*vz-uz*vx,hx=uy*vz-uz*vy,hz=ux*vy-uy*vx
   if(floor&&hi<=maxLevel&&det<-.016&&hx*hx+hz*hz<.55*det*det){
    // Increasing Z points south, hence a negative determinant faces up.
    const face={x:a.x,z:a.z,y:a.y,ux:vz/det,uz:-vx/det,vx:-uz/det,vz:ux/det,
                sx:hx/det,sz:hz/det,water,raised:bridge||field||kind==='Tread'||kind==='Terrace'||name.includes('看台')}
    store(surfaces,face,Math.min(a.x,b.x,c.x),Math.min(a.z,b.z,c.z),
      Math.max(a.x,b.x,c.x),Math.max(a.z,b.z,c.z))
   }
   if(water||field||kind==='Bitumen'||hi-lo<.033||det*det>.025*(hx*hx+hz*hz))continue
   const ab=ux*ux+uz*uz,ac=vx*vx+vz*vz,bc=(ux-vx)**2+(uz-vz)**2
   const longest=Math.max(ab,ac,bc)
   if(hi-lo<.19&&longest<.31**2||longest<.00025)continue
   // A stair's riser has its top at the tread. The allowed step height
   // below is measured from the last support, never from the look target.
   if(ab===longest)segment(a,b,lo,hi)
   else if(ac===longest)segment(a,c,lo,hi)
   else segment(b,c,lo,hi)
  }
 }
 function floorAt(x,z){
  const base=terrain(x,z)
  let level=base,water=-Infinity
  for(const f of surfaces.get(key(bin(x),bin(z)))||empty){
   const dx=x-f.x,dz=z-f.z
   const u=f.ux*dx+f.uz*dz
   if(u<-.0001||u>1.0001)continue
   const v=f.vx*dx+f.vz*dz
   if(v<-.0001||u+v>1.0001)continue
   const y=f.y+dx*f.sx+dz*f.sz
   if(f.water){water=y;continue}
   if(y>level&&(f.raised||y<base+1.4))level=y
  }
  return water>level-.13?NaN:level
 }
 function blocked(x,z,level,inspect){
  for(const w of walls.get(key(bin(x),bin(z)))||empty){
   if(w.hi<=level+.345||w.lo>=level+1.87)continue
   const dx=x-w.x,dz=z-w.z
   const t=Math.min(1,Math.max(0,(dx*w.dx+dz*w.dz)*w.k))
   if((dx-t*w.dx)**2+(dz-t*w.dz)**2<w.r2){
    inspect?.(w)
    return true
   }
  }
  return false
 }
 function append(mesh){for(const _ of build(mesh)){}}
 return {append,build,trunks,floorAt,blocked}
}
