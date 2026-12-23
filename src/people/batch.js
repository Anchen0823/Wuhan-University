import * as T from 'three'
import {figure,bones,stride} from './figure.js'
import {athletePose} from './stride.js'

// One row of joint transforms and garment colours per student. The row is
// selected by the instance, so a whole team shares a single material.
function clothing(transforms){
 const material=new T.MeshStandardMaterial({vertexColors:true,roughness:.84})
 material.customProgramCacheKey=()=>'outdoor-garments-v2'
 material.onBeforeCompile=shader=>{
  shader.uniforms.transforms={value:transforms}
  shader.vertexShader=`
    uniform highp sampler2D transforms;
    attribute vec4 tag;
    vec4 entry(int column){
     return texelFetch(transforms,ivec2(column,gl_InstanceID),0);
    }
  `+shader.vertexShader
   .replace('#include <color_vertex>',`
    #include <color_vertex>
    vColor.rgb*=entry(${bones*3}+int(tag.y)).rgb;
   `)
   .replace('#include <beginnormal_vertex>',`
    #include <beginnormal_vertex>
    int i=3*int(tag.x);
    mat4 rig=transpose(mat4(entry(i),entry(i+1),entry(i+2),vec4(0.,0.,0.,1.)));
    vec3 posed=(rig*vec4(position,1.)).xyz;
    mat3 basis=mat3(rig);
    if(tag.w>0.){
     mat4 lower=transpose(mat4(entry(i+3),entry(i+4),entry(i+5),vec4(0.,0.,0.,1.)));
     vec3 nextPoint=(lower*vec4(position+vec3(0.,tag.z,0.),1.)).xyz;
     posed=mix(posed,nextPoint,tag.w);
     basis=basis*(1.-tag.w)+mat3(lower)*tag.w;
     vec3 radial=basis*vec3(position.x,0.,position.z);
     posed+=radial*(length(position.xz)/max(.00001,length(radial))-1.);
    }
    objectNormal=normalize(basis*objectNormal);
   `)
   .replace('#include <begin_vertex>','vec3 transformed=posed;')
 }
 return material
}
export function batch(parent,winter,near,style,capacity){
 const pixels=new Float32Array(stride*4*capacity)
 const transforms=new T.DataTexture(pixels,stride,capacity,T.RGBAFormat,T.FloatType)
 const figures=new T.InstancedMesh(figure(winter,near,style),clothing(transforms),capacity)
 figures.name='Athletics / '+(winter?'cotton':'jersey')+(near?' / foreground':' / distance')
 figures.instanceMatrix.setUsage(T.DynamicDrawUsage)
 figures.frustumCulled=false
 figures.receiveShadow=true
 figures.count=0
 parent.add(figures)
 function add(actor,pose){
  const row=figures.count++
  if(row>=capacity)throw Error('Athletics batch full')
  const offset=row*stride*4
  for(let k=0;k<bones;k++){
   const m=pose[k].elements
   for(let j=0;j<3;j++){
    const i=offset+12*k+4*j
    pixels[i]=m[j];pixels[i+1]=m[j+4];pixels[i+2]=m[j+8];pixels[i+3]=m[j+12]
   }
  }
  for(let j=0;j<actor.kit.length;j++)actor.kit[j].toArray(pixels,offset+(bones*3+j)*4)
  figures.setMatrixAt(row,actor.matrix)
 }
 return {
  add,
  clear(){figures.count=0},
  finish(){
   figures.visible=figures.count!==0
   if(!figures.visible)return
   transforms.needsUpdate=true
   figures.instanceMatrix.needsUpdate=true
  }
 }
}

// Animated shadows on the plane, with one coverage value per fragment.
// Soft edge distances are measured in metres. The moving limbs are not
// baked into the stationary shadow map or left behind when a runner moves.
export function shadows(parent,capacity,winter){
 const g=new T.PlaneGeometry(1,1)
 g.rotateX(-Math.PI/2)
 const buffers={}
 for(const key of ['spine','calf1','calf2','thigh1','thigh2','arm1','arm2','contactFeet']){
  const attr=new T.InstancedBufferAttribute(new Float32Array(4*capacity),4)
  attr.setUsage(T.DynamicDrawUsage);buffers[key]=attr;g.setAttribute(key,attr)
 }
 const material=new T.ShaderMaterial({
  transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-2,
  uniforms:{shadowStrength:{value:winter?.083:.375}},
  vertexShader:`
   attribute vec4 spine,calf1,calf2,thigh1,thigh2,arm1,arm2,contactFeet;
   varying vec4 trunk,k1,k2,h1,h2,a1,a2,feet;
   varying vec2 p;
   void main(){
    vec4 place=instanceMatrix*vec4(position,1.);
    p=place.xz;
    trunk=spine;k1=calf1;k2=calf2;h1=thigh1;h2=thigh2;
    a1=arm1;a2=arm2;feet=contactFeet;
    gl_Position=projectionMatrix*modelViewMatrix*place;
   }`,
  fragmentShader:`
   varying vec4 trunk,k1,k2,h1,h2,a1,a2,feet;
   varying vec2 p;
   uniform float shadowStrength;
   float link(vec4 edge,float width){
    vec2 u=p-edge.xy,w=edge.zw-edge.xy;
    float k=clamp(dot(u,w)/max(.0001,dot(w,w)),0.,1.);
    return 1.-smoothstep(width*.48,width+.074,length(u-w*k));
   }
   void main(){
    float upper=max(link(trunk,.177),max(link(a1,.061),link(a2,.061)));
    float legs=max(max(link(h1,.086),link(h2,.086)),max(link(k1,.059),link(k2,.059)));
    float shoes=min(length(p-feet.xy),length(p-feet.zw));
    float ambient=.37*exp(-50.*shoes*shoes);
    gl_FragColor=vec4(.044,.042,.063,max(shadowStrength*max(upper,legs),ambient));
    #include <colorspace_fragment>
   }`
 })
 const mesh=new T.InstancedMesh(g,material,capacity)
 mesh.name='Athletics / moving contact'
 mesh.instanceMatrix.setUsage(T.DynamicDrawUsage)
 mesh.frustumCulled=false
 mesh.count=0
 parent.add(mesh)
 const box=new T.Matrix4().makeScale(3.82,1,3.78)
 const end=new T.Vector3()
 function add(actor,pose){
  const id=mesh.count++
  const m=actor.matrix
  box.setPosition(m.elements[12]+.59,m.elements[13]+.007,m.elements[14]-.45)
  mesh.setMatrixAt(id,box)
  function point(k,offset=0,shadowStrength=true){
   end.set(0,offset,0).applyMatrix4(pose[k]).applyMatrix4(m)
   const h=shadowStrength?end.y-m.elements[13]:0
   return [end.x+.85*h,end.z-.62*h]
  }
  const hip=point(2)
  buffers.spine.setXYZW(id,...hip,...point(1,.149))
  buffers.contactFeet.setXYZW(id,...point(5,0,false),...point(11,0,false))
  for(let i=1;i<=2;i++){
   const k=i===1?3:9
   const knee=point(k+1)
   buffers['thigh'+i].setXYZW(id,...hip,...knee)
   buffers['calf'+i].setXYZW(id,...knee,...point(k+2))
   buffers['arm'+i].setXYZW(id,...point(k+3),...point(k+5))
  }
 }
 return {
  add,
  clear(){mesh.count=0},
  finish(){
   mesh.visible=!!mesh.count
   if(!mesh.count)return
   for(const a of Object.values(buffers))a.needsUpdate=true
   mesh.instanceMatrix.needsUpdate=true
  }
 }
}

export function teams(parent,actors,winter,lite){
 const groups=new Map()
 const shade=shadows(parent,actors.length,winter)
 const sphere=new T.Sphere(new T.Vector3(),1.417)
 function begin(){
  for(const b of groups.values())b.clear()
  shade.clear()
 }
 function add(actor,camera,frustum,t){
  sphere.center.setFromMatrixPosition(actor.matrix)
  sphere.center.y+=.836
  const d=sphere.center.distanceTo(camera.position)
  if(!frustum.intersectsSphere(sphere)||d>(lite?182:243))return
  const near=d<(lite?16:28)
  const style=near?actor.style:actor.style%2
  const k=style+(near?4:0)
  if(!groups.has(k))groups.set(k,batch(parent,winter,near,style,actors.length))
  const pose=athletePose(actor,t)
  groups.get(k).add(actor,pose)
  if(d<(lite?88:122))shade.add(actor,pose)
  return true
 }
 function finish(){
  for(const b of groups.values())b.finish()
  shade.finish()
 }
 return {begin,add,finish}
}
