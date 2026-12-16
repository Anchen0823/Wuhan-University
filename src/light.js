import * as T from 'three'
import {season} from './xinghu.js'
import {N8AOPass} from 'n8ao'
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js'
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js'
import {FXAAShader} from 'three/addons/shaders/FXAAShader.js'

// A horizon, a blue zenith and soft bands of high cloud, in linear colour.
// The same analytic sky is visible in the curtain walls, so panning a camera
// moves their highlights without an environment texture or extra render pass.
const daylight=`
 float skyHash(vec2 p){
  vec3 t=fract(p.xyx*vec3(.1031,.103,.0973));
  t+=dot(t,t.yzx+33.33);
  return fract((t.x+t.y)*t.z);
 }
 float skyNoise(vec2 p){
  vec2 q=floor(p),f=fract(p);
  f=f*f*(3.-2.*f);
  return mix(mix(skyHash(q),skyHash(q+vec2(1.,0.)),f.x),
             mix(skyHash(q+vec2(0.,1.)),skyHash(q+1.),f.x),f.y);
 }
 vec3 skyColor(vec3 r){
  float h=max(r.y,0.);
  vec3 sky=mix(vec3(.735,.825,.846),vec3(.143,.406,.706),1.-exp(-3.35*h));
  vec2 p=r.xz/vec2(h+.072)*1.75;
  float vapor=.6*skyNoise(p)+.25*skyNoise(2.57*p)+.15*skyNoise(7.08*p);
  sky=mix(sky,vec3(.985,.979,.926),.55*smoothstep(.52,.84,vapor)*smoothstep(0.,.21,h));
  float sun=max(0.,dot(r,normalize(vec3(-.85,1.,.62))));
  vec3 dusk=mix(vec3(.62,.67,.779),vec3(.177,.226,.361),1.-exp(-3.04*h));
  dusk+=.052*(vapor-.56);
  return mix(sky+vec3(.38,.327,.26)*pow(sun,15.),dusk,winter);
 }
`
export function skyline(scene){
 const sky=new T.Mesh(new T.SphereGeometry(7600,32,16),new T.ShaderMaterial({
  uniforms:{winter:season},
  vertexShader:`varying vec3 ray;
  void main(){ray=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:'uniform float winter;\n'+daylight+`
  varying vec3 ray;
  void main(){
   gl_FragColor=vec4(skyColor(normalize(ray)),1.);
   #include <colorspace_fragment>
  }`,
  depthWrite:false,side:T.BackSide
 }))
 sky.frustumCulled=false
 sky.renderOrder=100
 scene.add(sky)
 return sky
}

export function contact(renderer,scene,camera){
 if(!renderer.extensions.has('EXT_color_buffer_float'))return null
 const comp=new EffectComposer(renderer)
 const ao=new N8AOPass(scene,camera,innerWidth,innerHeight)
 // This pass renders its own geometry buffer, independently of canvas antialiasing.
 const gl=renderer.getContext()
 const samples=gl.getInternalformatParameter(gl.RENDERBUFFER,gl.RGBA16F,gl.SAMPLES)
 if(!matchMedia('(pointer:coarse)').matches&&innerWidth>=720&&samples.includes(4)){
  ao.beautyRenderTarget.samples=4
 }
 ao.setQualityMode('Medium')
 Object.assign(ao.configuration,{aoRadius:4.2,intensity:3.6,distanceFalloff:1.35,color:new T.Color(0x332216),gammaCorrection:true,halfRes:true})
 comp.addPass(ao)
 const fxaa=new ShaderPass(FXAAShader)
 comp.addPass(fxaa)
 return {
  resize(){
   const ratio=renderer.getPixelRatio()
   comp.setPixelRatio(ratio)
   comp.setSize(innerWidth,innerHeight)
   fxaa.uniforms.resolution.value.set(1/(innerWidth*ratio),1/(innerHeight*ratio))
  },
  render(d){
   ao.configuration.aoRadius=T.MathUtils.clamp(d*.025,.63,9)
   comp.render()
  }
 }
}

// Keep the pattern fixed to the stone even as the camera moves.
export function surface(mat,isTree=false){
 const lake=mat.name==='Lake'
 const glass=mat.name==='Glazing'
 const key=mat.name
 const snow=isTree||['Paint','Stone','Tile','Cladding','Granite','Track','Foliage','Fabric','Timber','Metalwork','Relief'].includes(key)
 const coat=isTree||key==='Foliage'?'.88':key==='Relief'||key==='Track'?'1.033':'.965'
 const wet=key==='Paving'||key==='Bitumen'
 const lamp={LampStrip:2.1,Lantern:5.3,SignLit:1.9,WindowLight:.87,Lettering_fff9ea:1.52}[key]
 if(key==='Showcase'){
  mat.transparent=true
  mat.opacity=.272
  mat.depthWrite=false
 }
 const grain=mat.name==='Track'?'.175':mat.name==='Granite'?'.145':'.09'
 const code=lake?
 `vec2 p=pos.xz;
  float ripple=sin(.38*p.y+sin(.12*p.x))*cos(.077*p.x+.34*p.y)+.44*sin(1.41*p.y+.27*p.x);
  diffuseColor.rgb*=.98+.05*ripple+.13*sin(p.y*.009+sin(p.x*.013));
  diffuseColor.rgb+=vec3(.16,.19,.18)*smoothstep(1.17,1.4,ripple);`:
 isTree?
 `float lightness=.83+.18*noise3(pos*2.7)+.15*noise3(pos*7.3);
  diffuseColor.rgb*=lightness;`:
 `float cover=1.-smoothstep(.075,.35,length(fwidth(pos)));
  diffuseColor.rgb*=1.+cover*(${grain}*(noise3(pos*17.)-.5)+.065*(noise3(pos*4.)-.5))+.035*(noise3(pos*.73)-.5);`
 // Reuse a compiled program for materials with identical shader additions.
 const variant=[isTree,lake,glass,snow&&coat,wet,lamp,grain].join('/')
 mat.customProgramCacheKey=()=>variant
 mat.onBeforeCompile=shader=>{
  shader.uniforms.winter=season
  shader.vertexShader='varying vec3 pos;\n'+shader.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
   vec4 w=vec4(transformed,1.);
   #ifdef USE_INSTANCING
    w=instanceMatrix*w;
   #endif
   pos=(modelMatrix*w).xyz;`)
  shader.fragmentShader=`uniform float winter;
  varying vec3 pos;
  float hashp(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
  float noise3(vec3 p){
   vec3 a=floor(p),f=fract(p);f=f*f*(3.-2.*f);
   vec3 x=vec3(1,0,0),y=x.zxy,z=x.yzx;
   return mix(mix(mix(hashp(a),hashp(a+x),f.x),mix(hashp(a+y),hashp(a+y+x),f.x),f.y),
    mix(mix(hashp(a+z),hashp(a+z+x),f.x),mix(hashp(a+z+y),hashp(a+1.),f.x),f.y),f.z);
  }
  `+shader.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n'+code)
  if(snow)shader.fragmentShader=shader.fragmentShader.replace('#include <normal_fragment_maps>',`
   #include <normal_fragment_maps>
   if(winter>.01){
    float up=inverseTransformDirection(normal,viewMatrix).y;
    float depth=up+.49*noise3(pos*2.83);
    float cover=smoothstep(${coat},${coat}+.194,depth);
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.824,.858,.913),cover*winter*.968);
    roughnessFactor=mix(roughnessFactor,.88,cover*winter);
   }`)
  if(wet)shader.fragmentShader=shader.fragmentShader.replace('#include <roughnessmap_fragment>',`
   #include <roughnessmap_fragment>
   roughnessFactor=mix(roughnessFactor,.24+.137*noise3(pos*6.9),winter);
   diffuseColor.rgb*=1.-.32*winter;`)
  if(lamp)shader.fragmentShader=shader.fragmentShader.replace('#include <emissivemap_fragment>',`
   #include <emissivemap_fragment>
   totalEmissiveRadiance+=diffuseColor.rgb*mix(.05,${lamp},winter)
    *${key==='LampStrip'?'vec3(1.,.65,.54)':'vec3(1.)'};`)
  if(glass)shader.fragmentShader='uniform float winter;\n'+daylight+shader.fragmentShader.replace('uniform float winter;','').replace('#include <opaque_fragment>',`
   vec3 worldNormal=inverseTransformDirection(normal,viewMatrix);
   vec3 viewRay=normalize(pos-cameraPosition);
   vec3 r=reflect(viewRay,worldNormal);
   float facing=abs(dot(viewRay,worldNormal));
   float fresnel=.13+.37*pow(1.-facing,3.);
   float canopy=.22*(noise3(vec3(r.xz*8.,.08*pos.y))-.5);
   float horizon=smoothstep(-.12,.21,r.y-canopy);
   vec3 reflection=mix(vec3(.085,.138,.119),skyColor(r),horizon);
   outgoingLight=mix(outgoingLight,reflection,fresnel);
   #include <opaque_fragment>`)
 }
}

