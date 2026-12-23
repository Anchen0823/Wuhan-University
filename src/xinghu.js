import * as T from 'three'
import {Reflector} from 'three/addons/objects/Reflector.js'

export const season={value:0}
export const lakeside=new Set(['xinghu','grove','stonegarden','lake-road','coffee'])

// The mesh in the GLB is the actual shoreline, already triangulated.
// Recover its plane after glTF dequantisation so the mirrored camera clips at
// water level, not at the origin of the glTF scene.
export function pondReflection(mesh,scene,renderer,mobile){
 const coords=mesh.geometry.attributes.position
 const vertices=[],point=new T.Vector3()
 const center=new T.Box3().setFromObject(mesh).getCenter(new T.Vector3())
 for(let i=0;i<coords.count;i++){
  point.fromBufferAttribute(coords,i).applyMatrix4(mesh.matrixWorld).sub(center)
  vertices.push(point.x,-point.z,0)
 }
 const geometry=new T.BufferGeometry()
 geometry.setAttribute('position',new T.Float32BufferAttribute(vertices,3))
 geometry.setIndex(mesh.geometry.index.clone())
 const shader={
  name:'XinghuReflection',
  uniforms:{...Reflector.ReflectorShader.uniforms,winter:{value:0}},
  vertexShader:`
   uniform mat4 textureMatrix;
   varying vec4 waterUV;
   varying vec3 world;
   void main(){
    waterUV=textureMatrix*vec4(position,1.);
    world=(modelMatrix*vec4(position,1.)).xyz;
    gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
   }`,
  fragmentShader:`
   uniform sampler2D tDiffuse;
   uniform float winter;
   varying vec4 waterUV;
   varying vec3 world;
   void main(){
    vec3 v=normalize(cameraPosition-world);
    vec2 p=world.xz;
    float swell=sin(p.x*.63+1.82*p.y)+.45*sin(3.72*p.y-.41*p.x);
    float chop=.39*sin(6.04*p.y+1.48*p.x+swell)*sin(4.8*p.x+7.17*p.y);
    float f=pow(1.-max(0.,v.y),3.);
    vec2 uv=waterUV.xy/waterUV.w;
    uv+=vec2(chop,swell+chop)*mix(.0018,.003,1.-f);
    vec2 offset=vec2(.00043,.00138+.0011*chop);
    vec3 image=texture2D(tDiffuse,uv).rgb*.5
        +.25*(texture2D(tDiffuse,uv+offset).rgb+texture2D(tDiffuse,uv-offset).rgb);
    vec3 depth=mix(vec3(.076,.217,.195),vec3(.055,.084,.073),winter);
    vec3 hue=mix(vec3(.80,.94,.85),vec3(.875,.907,.827),winter);
    vec3 water=mix(depth*(1.+.029*swell),image*hue,.22+.677*f);
    water+=smoothstep(.63,1.62,image.r)*vec3(.23,.12,.027);
    gl_FragColor=vec4(water,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
   }`
 }
 const mirror=new Reflector(geometry,{textureWidth:mobile?544:1008,textureHeight:mobile?544:680,
  multisample:0,clipBias:.0004,shader})
 mirror.rotation.x=-Math.PI/2
 mirror.camera.layers.set(1)
 mirror.position.copy(center)
 mirror.material.uniforms.winter=season
 if(!renderer.extensions.has('EXT_color_buffer_float'))mirror.getRenderTarget().texture.type=T.UnsignedByteType
 mirror.name='星湖水面'
 scene.add(mirror)
 return camera=>{
  // Avoid the second scene pass in the campus overview and other districts.
  mirror.visible=camera.position.y>center.y+.016&&camera.position.distanceTo(center)<156
  mesh.visible=!mirror.visible
 }
}

// Keep only the nearest pools of warm light active. These locations match
// the lamp, pier and terrace geometry, in east / north / local height.
const streetLamps=[[-617,-1103.754],[-604,-1099.376],[-588,-1103.814],[-576,-1099.306],
                   [-555,-1103.834],[-533,-1099.406],[-520,-1104.064],[-498,-1103.934]]
const pools=[
 [-582,-1156,-.53,7],[-587,-1160,-.53,7],[-578.6,-1148.1,-.53,7],
 [-573,-1140.9,-.53,7],[-566.9,-1136.1,-.53,7],[-582,-1129.77,-.53,7],
 [-577.45,-1147.45,2.27,14],[-612,-1169,4.3,29],[-596,-1110.98,3.29,28],
 [-589.87,-1110.7,3.3,27],[-601.1,-1122.62,2.72,24],[-622,-1194,2.39,20],
 [-607,-1159,2.56,21],[-561.74,-1084.1,3.6,26],[-554.87,-1092.2,2.79,17],
 ...streetLamps.map(p=>[...p,5.36,77])
].map(([x,y,z,w])=>({position:new T.Vector3(x,16+z,-y),power:w}))

// Soft halos anchored to the lamp heads. Depth testing keeps the glow
// behind buildings, without a second full-screen blur on mobile devices.
function halos(){
 const bulbs=[
  ...streetLamps.map(([x,y])=>[x,21.55,-y]),
  ...[[-601,-1112.01],[-589.87,-1110.719],[-601.41,-1122.626],[-586.73,-1118.3]].map(([x,y])=>[x,19.66,-y]),
  ...[[-622,-1194],[-607,-1159],[-608.4,-1144],[-584,-1125.15],
      [-600,-1126.39],[-563.2,-1111.3],[-573.9,-1115.3]].map(([x,y])=>[x,18.95,-y]),
  [-561.74,19.99,1084.09]
 ]
 const geometry=new T.BufferGeometry()
 geometry.setAttribute('position',new T.Float32BufferAttribute(bulbs.flat(),3))
 const mat=new T.ShaderMaterial({
  depthWrite:false,transparent:true,blending:T.AdditiveBlending,
  vertexShader:`
   varying float fade;
   void main(){
    vec4 p=modelViewMatrix*vec4(position,1.);
    float d=length(p.xyz);
    fade=smoothstep(1.2,5.,d)*(1.-smoothstep(44.,116.,d));
    gl_PointSize=clamp(3100.*projectionMatrix[1][1]/max(d,1.),12.,288.);
    p.xyz-=.285*normalize(p.xyz);
    gl_Position=projectionMatrix*p;
   }`,
  fragmentShader:`
   varying float fade;
   void main(){
    vec2 p=gl_PointCoord-.5;
    float r2=dot(p,p);
    gl_FragColor=vec4(1.,.788,.41,fade*(.134*exp(-21.*r2)+.31*exp(-295.*r2)));
   }`
 })
 return new T.Points(geometry,mat)
}
export function accents(scene,small){
 const lights=Array.from({length:small?2:4},()=>new T.PointLight(0xffd595,0,12,2))
 const glow=halos()
 scene.add(...lights,glow)
 const last=new T.Vector3()
 return (camera,target)=>{
  const point=target.clone().lerp(camera.position,.34)
  glow.visible=!!season.value&&camera.position.y<81
  if(!season.value||point.distanceToSquared(new T.Vector3(-575,18,1145))>154**2){
   for(const l of lights)l.intensity=0
   last.set(0,0,0)
   return
  }
  if(point.distanceToSquared(last)<1.6)return
  last.copy(point)
  const byDistance=p=>p.position.distanceToSquared(point)
  const order=pools.slice().sort((a,b)=>byDistance(a)-byDistance(b))
  lights.forEach((light,i)=>{
   light.position.copy(order[i].position)
   light.intensity=order[i].power
  })
 }
}
