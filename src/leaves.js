import * as T from 'three'
import {season} from './xinghu.js'

// One atlas for new growth, evergreen shoots, conifers, hanging willow
// whips and bark. Each page is a seeded branching structure in UV space.
export function prng(seed){
 return (min=0,max=1)=>{
  seed=(Math.imul(seed,1664525)+1013904223)>>>0
  return min+(max-min)*(seed/4294967296)
 }
}
function atlas(lite){
 const side=lite?256:512,r=prng(40592)
 const sheet=document.createElement('canvas')
 sheet.width=4*side;sheet.height=2*side
 const q=sheet.getContext('2d',{alpha:true})
 q.scale(side/512,side/512)
 const tau=2*Math.PI
 function leaf(x,y,L,w,angle,light){
  const lum=Math.floor(Math.min(255,light))
  q.fillStyle='rgb('+lum+' '+lum+' '+Math.floor(lum*.936)+')'
  q.save();q.translate(x,y);q.rotate(angle)
  q.beginPath();q.moveTo(0,0)
  q.bezierCurveTo(.24*L,-w,.73*L,-.61*w,L,0)
  q.bezierCurveTo(.64*L,.81*w,.26*L,.95*w,0,0)
  q.fill()
  q.fillStyle='rgba(33,47,29,.17)'
  q.beginPath();q.moveTo(0,0)
  q.bezierCurveTo(.24*L,-w,.73*L,-.61*w,L,0)
  q.fill();q.restore()
 }
 function twig(x,y,angle,length,width,depth,kind){
  const conifer=kind===1,willow=kind===2
  const segments=depth?7:9
  const pinch=r(-.37,.37)
  for(let i=0;i<segments;i++){
   const t=(i+1)/segments,d=length/segments
   angle+=pinch*.13+r(-.084,.084)
   const a=x+d*Math.cos(angle),b=y+d*Math.sin(angle)
   const w=width*(1-.78*t)
   q.strokeStyle=depth?'#98816b':'#baa57c'
   q.lineWidth=w
   q.beginPath();q.moveTo(x,y);q.lineTo(a,b);q.stroke()
   if(depth&&i>0){
    const k=i%2?1:-1
    const scale=(1-.48*t)*r(.49,.685)
    twig(a,b,angle+k*r(.43,1.14),length*scale,w*.59,depth-1,kind)
   }
   if(!depth||i>segments-3){
    const base=conifer?16:willow?32:20
    for(const sign of [-1,1]){
     const factor=sign>0?1:.43
     const theta=angle+sign*(willow?r(.2,.66):r(.27,1.52))
     leaf(x+(a-x)*factor,y+(b-y)*factor,base*r(.67,1.26),base*(conifer?.19:willow?.167:r(.39,.719)),theta,r(144,256))
    }
   }
   x=a;y=b
  }
 }
 for(let i=0;i<8;i++){
  q.save()
  q.translate((i%4)*512,Math.floor(i/4)*512)
  q.beginPath();q.rect(4,4,504,504);q.clip()
  if(i===7){
   q.fillStyle='#cdc4b9';q.fillRect(0,0,512,512)
   for(let j=0;j<1550;j++){
    const x=r(-27,517),y=r(-100,517),d=r(5,176),s=r(-16,16)
    q.beginPath();q.moveTo(x,y)
    q.bezierCurveTo(x+s*.12,y+.13*d,x+s*1.3,y+.78*d,x+s,y+d)
    q.strokeStyle=r()<.5?'rgba(47,38,29,.23)':'rgba(255,249,240,.32)'
    q.lineWidth=r(1,8);q.stroke()
   }
   for(let i=0;i<300;i++){
    const x=r(0,512),y=r(0,512)
    q.fillStyle=r()<.6?'rgba(73,81,62,.23)':'rgba(247,237,209,.38)'
    q.beginPath()
    for(let j=0;j<10;j++)q.lineTo(x+r(4,12)*Math.sin(j*tau/10),y+r(7,29)*Math.cos(j*tau/10))
    q.fill()
   }
  }else if(i===6){
   for(const p of [-.21,-.035,.131])twig(252,465,-Math.PI/2+p,r(313,397),4,2,2)
  }else{
   const kind=i>=4?1:0
   const azimuth=-Math.PI/2+r(-.09,.09)
   for(const p of [-.52,.46,0])twig(256,471,azimuth+p,(p?282:359)*r(.926,1.036),p?4.85:6.41,2,kind)
  }
  q.restore()
 }
 const map=new T.CanvasTexture(sheet)
 map.flipY=false
 map.anisotropy=lite?1:4
 return map
}

export function leafMaterial(lite){
 const mat=new T.MeshStandardMaterial({
  vertexColors:true,map:atlas(lite),name:'Branch',roughness:.856,
  side:T.DoubleSide,alphaTest:.29,alphaToCoverage:true
 })
 mat.shadowSide=T.DoubleSide
 const depth=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,map:mat.map,
  side:T.DoubleSide,alphaTest:.32})
 depth.onBeforeCompile=s=>{
  s.uniforms.winter=season
  s.vertexShader='attribute vec2 growth; varying float rank;\n'+s.vertexShader
    .replace('#include <begin_vertex>','#include <begin_vertex>\n rank=growth.y;')
  s.fragmentShader='uniform float winter; varying float rank;\n'+s.fragmentShader
    .replace('#include <alphatest_fragment>','if(winter>.5&&rank<.01)discard;\n#include <alphatest_fragment>')
 }
 mat.depthPass=depth
 mat.onBeforeCompile=s=>{
  s.uniforms.winter=season
  s.vertexShader='attribute vec3 leafWinter; attribute vec2 growth; varying vec2 vigor; uniform float winter;\n'+s.vertexShader
  s.vertexShader=s.vertexShader.replace('#include <color_vertex>',`
   #include <color_vertex>
   vigor=growth;
   vColor.rgb=mix(vColor.rgb,leafWinter,winter);
  `)
  s.fragmentShader='varying vec2 vigor; uniform float winter;\n'+s.fragmentShader
  s.fragmentShader=s.fragmentShader.replace('#include <alphatest_fragment>',`
   if(winter>.5&&vigor.y<.01) discard;
   // Compensate mipmap coverage on very small leaves. No billboard rotation.
   diffuseColor.rgb/=max(.52,diffuseColor.a);
   #include <alphatest_fragment>
  `).replace('#include <normal_fragment_maps>',`
   #include <normal_fragment_maps>
   if(!gl_FrontFacing&&vigor.x>.0)normal=-normal;
   float tuft=smoothstep(.94,1.,vigor.y);
   diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.68,.76,.824),
    winter*tuft*vigor.x*smoothstep(.63,.94,inverseTransformDirection(normal,viewMatrix).y)*.94);
  `).replace('#include <opaque_fragment>',`
   outgoingLight+=vigor.x*diffuseColor.rgb*(.12+.26*max(0.,-dot(normal,normalize(vViewPosition))))*(1.-.63*winter);
   #include <opaque_fragment>
  `)
 }
 return mat
}
