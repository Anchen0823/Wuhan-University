import * as T from 'three'
import {N8AOPass} from 'n8ao'
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js'
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js'
import {FXAAShader} from 'three/addons/shaders/FXAAShader.js'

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
