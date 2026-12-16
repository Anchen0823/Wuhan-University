import * as T from 'three'
import {N8AOPass} from 'n8ao'
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js'
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js'
import {FXAAShader} from 'three/addons/shaders/FXAAShader.js'

export function contact(renderer,scene,camera){
 if(!renderer.extensions.has('EXT_color_buffer_float'))return null
 const comp=new EffectComposer(renderer)
 const ao=new N8AOPass(scene,camera,innerWidth,innerHeight)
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
 const code=lake?
 `vec2 p=pos.xz;
  float ripple=sin(.38*p.y+sin(.12*p.x))*cos(.077*p.x+.34*p.y)+.44*sin(1.41*p.y+.27*p.x);
  diffuseColor.rgb*=.98+.05*ripple+.13*sin(p.y*.009+sin(p.x*.013));
  diffuseColor.rgb+=vec3(.16,.19,.18)*smoothstep(1.17,1.4,ripple);`:
 isTree?
 `float lightness=.83+.18*noise3(pos*2.7)+.15*noise3(pos*7.3);
  diffuseColor.rgb*=lightness;`:
 `float cover=1.-smoothstep(.075,.35,length(fwidth(pos)));
  diffuseColor.rgb*=1.+cover*(.09*(noise3(pos*17.)-.5)+.065*(noise3(pos*4.)-.5))+.035*(noise3(pos*.73)-.5);`
 mat.customProgramCacheKey=()=>isTree?'leaf':lake?'lake':'stone'
 mat.onBeforeCompile=shader=>{
  shader.vertexShader='varying vec3 pos;\n'+shader.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
   vec4 w=vec4(transformed,1.);
   #ifdef USE_INSTANCING
    w=instanceMatrix*w;
   #endif
   pos=(modelMatrix*w).xyz;`)
  shader.fragmentShader=`varying vec3 pos;
  float hashp(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
  float noise3(vec3 p){
   vec3 a=floor(p),f=fract(p);f=f*f*(3.-2.*f);
   vec3 x=vec3(1,0,0),y=x.zxy,z=x.yzx;
   return mix(mix(mix(hashp(a),hashp(a+x),f.x),mix(hashp(a+y),hashp(a+y+x),f.x),f.y),
    mix(mix(hashp(a+z),hashp(a+z+x),f.x),mix(hashp(a+z+y),hashp(a+1.),f.x),f.y),f.z);
  }
  `+shader.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n'+code)
 }
}

