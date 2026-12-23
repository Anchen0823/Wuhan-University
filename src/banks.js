import * as T from 'three'

// Rasterise an irradiance mask from the actual strips, in metres, once at
// load. Two fields distinguish the rough shore from the raised spans. This
// lets the shader light the water at the masonry without parallel light rows.
export function banks(batch,centre,mobile){
 const size=mobile?320:640,extent=142
 const result=new Uint8Array(size*size*4)
 const s=size/extent,ox=size*.5-centre.x*s,oy=size*.5-centre.z*s
 for(const item of batch){
  if(item.material.name!=='LampStrip')continue
  const channel=item.name.includes('驳岸')?0:1
  const limit=s*(channel===0?4.7:2.38)
  const {attributes:{position},index}=item.geometry
  const pts=Array.from({length:position.count},(_,i)=>{
   const p=new T.Vector3().fromBufferAttribute(position,i).applyMatrix4(item.matrixWorld)
   return [p.x*s+ox,p.z*s+oy]
  })
  const seen=new Set()
  for(let i=0;i<index.count;i+=3){
   for(let k=0;k<3;k++){
    const a=index.getX(i+k),b=index.getX(i+(k+1)%3)
    const id=Math.min(a,b)*pts.length+Math.max(a,b)
    if(seen.has(id))continue
    seen.add(id)
    const [x,y]=pts[a],[u,v]=pts[b]
    const dx=u-x,dy=v-y,l=dx*dx+dy*dy
    if(l<.09)continue
    const x1=Math.min(size-1,Math.ceil(Math.max(x,u)+limit)),y1=Math.min(size-1,Math.ceil(Math.max(y,v)+limit))
    const x0=Math.max(0,Math.floor(Math.min(x,u)-limit)),y0=Math.max(0,Math.floor(Math.min(y,v)-limit))
    for(let row=y0;row<=y1;row++)for(let col=x0;col<=x1;col++){
     const p=col+.5-x,q=row+.5-y
     const t=Math.min(1,Math.max(0,(dx*p+dy*q)/l))
     const d=Math.sqrt((p-t*dx)**2+(q-t*dy)**2)
     if(d>=limit)continue
     const m=4*(row*size+col)+channel
     result[m]=Math.max(result[m],Math.round(255*(1-d/limit)))
    }
   }
  }
 }
 const map=new T.DataTexture(result,size,size)
 map.minFilter=map.magFilter=T.LinearFilter
 map.needsUpdate=true
 return {map,plane:new T.Vector3(centre.x,centre.z,1/extent)}
}
