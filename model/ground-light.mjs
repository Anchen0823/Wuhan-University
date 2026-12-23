// Sparse, ground-space ambient occlusion for first-person views.
// Rasterise the actual geometry before meshopt. Narrow/contact and broad
// footprints survive even when an occluder is just outside the viewport.
import {readFile} from 'node:fs/promises'
import sharp from 'sharp'

const x0=-1048,z0=928,w=768,h=320,scale=8
const width=w*scale,height=h*scale,raw={width,height,channels:1}
const count=width*height
const ix=(x,z)=>x+width*z
const clamp=(x,a,b)=>Math.min(Math.max(x,a),b)
const skip=new Set(['Pond','Lake','Track','Bitumen','FootSlab','Marking','Drain','SnowCap','WindowLight','LampStrip','Showcase'])
const source=/^(西区|国软|竹园|星湖|测绘遥感|信息学部)/

export async function bakeGround(scene,root){
 const floor=new Float32Array(count),near=Buffer.alloc(count),broad=Buffer.alloc(count)
 const meshes=scene.listChildren()
 // Rasterise in the exported east, up, south frame. Buildings, furniture,
 // railings and parked vehicles form a union instead of darkening per face.
 function stamp(node,terrain=false){
  const matrix=node.getWorldMatrix()
  for(const prim of node.getMesh().listPrimitives()){
   const slot=prim.getMaterial().getName()
   if(skip.has(slot))continue
   const positions=prim.getAttribute('POSITION')
   const indices=prim.getIndices()?.getArray(),a=positions.getArray()
   const v=new Float32Array(a.length)
   for(let i=0;i<v.length;i+=3){
    const x=a[i],y=a[i+1],z=a[i+2]
    v[i]=(matrix[0]*x+matrix[4]*y+matrix[8]*z+matrix[12]-x0)*scale-.5
    v[i+1]=matrix[1]*x+matrix[5]*y+matrix[9]*z+matrix[13]
    v[i+2]=(matrix[2]*x+matrix[6]*y+matrix[10]*z+matrix[14]-z0)*scale-.5
   }
   for(let j=0,n=indices?.length??a.length/3;j<n;j+=3){
    const p=indices?3*indices[j]:j*3,q=indices?3*indices[j+1]:p+3,r=indices?3*indices[j+2]:p+6
    const x=v[p],y=v[p+1],z=v[p+2]
    if(!terrain&&Math.min(y,v[q+1],v[r+1])>23)continue
    const u=v[q]-x,l=v[q+1]-y,d=v[q+2]-z,m=v[r]-x,t=v[r+1]-y,s=v[r+2]-z
    const det=u*s-m*d
    if(Math.abs(det)<.019)continue
    const xa=Math.max(0,Math.ceil(x+Math.min(0,u,m))),xb=Math.min(width-1,x+Math.max(0,u,m))
    const za=Math.max(0,Math.ceil(z+Math.min(0,d,s))),zb=Math.min(height-1,z+Math.max(0,d,s))
    for(let b=za;b<=zb;b++)for(let c=xa;c<=xb;c++){
     const f=((c-x)*s-(b-z)*m)/det,g=((b-z)*u-(c-x)*d)/det
     if(f<-.0001||g<-.0001||f+g>1.0001)continue
     const i=ix(c,b),level=y+f*l+g*t
     if(terrain){floor[i]=level;continue}
     const delta=level-floor[i]
     if(delta<.274||delta>4.1)continue
     near[i]=Math.max(near[i],clamp(290-121*delta,0,242))
     broad[i]=Math.max(broad[i],clamp(246-29*delta,0,230))
    }
   }
  }
 }
 stamp(meshes.find(n=>n.getName()==='Relief'),true)
 for(const n of meshes)if(source.test(n.getName()))stamp(n)
 const groves=JSON.parse(await readFile(root+'public/groves.json','utf8'))
 for(const [x,y,_,size] of groves){
  const a=(x-x0)*scale-.5,b=(-y-z0)*scale-.5,r=clamp(size*.194,1.21,3.09)*scale
  if(a<0||a>=width||b<0||b>=height)continue
  for(let z=Math.max(0,Math.floor(b-r));z<=Math.min(height-1,b+r);z++){
   for(let u=Math.max(0,Math.floor(a-r));u<=Math.min(width-1,a+r);u++){
    const i=ix(u,z),d2=((a-u)**2+(b-z)**2)/(r*r)
    near[i]=Math.max(near[i],219*Math.exp(-34*d2))
    broad[i]=Math.max(broad[i],121*Math.max(1-d2,0))
   }
  }
 }
 const smooth=(data,r)=>sharp(data,{raw}).blur(r).greyscale().raw().toBuffer()
 const [base,inner,outer]=await Promise.all([smooth(near,1.34),smooth(broad,3.68),smooth(broad,10.1)])
 for(let i=0;i<count;i++)near[i]=Math.round(255-.435*base[i]-.266*inner[i]-.271*outer[i])
 await sharp(near,{raw}).webp({quality:94,effort:5}).toFile(root+'public/surfaces/cover.webp')
}
