import * as T from 'three'

// Use the same single playing surface for rendering and walk regression
// tests. The individual painted stripes shouldn't act as tiny stairs.
export function fieldPlane(mesh,box=new T.Box3().setFromObject(mesh,true)){
 const size=box.getSize(new T.Vector3()),center=box.getCenter(new T.Vector3())
 const flat=new T.PlaneGeometry(size.x,size.z)
 flat.rotateX(-Math.PI/2)
 center.y=box.max.y-.035
 flat.translate(center.x,center.y,center.z)
 flat.applyMatrix4(mesh.matrixWorld.clone().invert())
 return flat
}

// The lane lines in Blender are editable 10 cm ribbons. At an oblique angle
// a ribbon can fall between screen pixels. Rasterise the *actual GLB faces*
// together once, so texture mipmaps preserve the coverage of every stripe.
// Keep posts, nets, athletes, stands and all vertical geometry in 3D.
export function paintField(mesh,renderer,lite){
 const geometry=mesh.geometry
 const {position,color}=geometry.attributes
 const index=geometry.index
 if(!index||!color)return
 const coords=Array.from({length:position.count},(_,i)=>
  new T.Vector3().fromBufferAttribute(position,i).applyMatrix4(mesh.matrixWorld))
 const box=new T.Box3().setFromPoints(coords)
 const size=box.getSize(new T.Vector3())
 const length=Math.min(renderer.capabilities.maxTextureSize,
  matchMedia('(pointer:coarse)').matches?2048:lite?3584:6144)
 const sheet=document.createElement('canvas')
 sheet.width=Math.round(length*size.x/size.z)
 sheet.height=length
 const ctx=sheet.getContext('2d',{alpha:false})
 if(!ctx)return
 const layers=new Map()
 const pigment=new T.Color()
 for(let n=0;n<index.count;n+=3){
  const i=index.getX(n)
  const a=coords[i],b=coords[index.getX(n+1)],c=coords[index.getX(n+2)]
  if(a.y<box.max.y-.128||Math.abs(a.y-b.y)+Math.abs(b.y-c.y)>.004)continue
  const shade=pigment.fromBufferAttribute(color,i).getStyle()
  const layer=Math.round(a.y*1000)
  if(!layers.has(layer))layers.set(layer,new Map())
  const colors=layers.get(layer)
  if(!colors.has(shade))colors.set(shade,new Path2D())
  const path=colors.get(shade)
  path.moveTo(a.x,a.z)
  path.lineTo(b.x,b.z)
  path.lineTo(c.x,c.z)
  path.closePath()
 }
 if(layers.size<3)return
 ctx.fillStyle='#5b9086'
 ctx.fillRect(0,0,sheet.width,sheet.height)
 ctx.scale(sheet.width/size.x,sheet.height/size.z)
 ctx.translate(-box.min.x,-box.min.z)
 for(const [,colors] of [...layers].sort(([a],[b])=>a-b)){
  for(const [shade,path] of colors){
   ctx.fillStyle=shade
   ctx.fill(path)
  }
 }
 const pattern=new T.CanvasTexture(sheet)
 pattern.colorSpace=T.SRGBColorSpace
 pattern.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy())
 mesh.geometry=fieldPlane(mesh,box)
 mesh.material=new T.MeshStandardMaterial({map:pattern,roughness:.92,name:'Track'})
 geometry.dispose()
}
