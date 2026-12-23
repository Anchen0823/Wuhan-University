import * as T from 'three'
import {N8AOPass} from 'n8ao'

// N8AO already renders the beauty pass to a multisampled texture. Composite
// directly to the canvas, avoiding two full-resolution ping-pong targets and
// a second antialiasing pass. The court has its own baked contact lighting.
export function contact(renderer,scene,camera){
 if(!renderer.extensions.has('EXT_color_buffer_float'))return null
 const gl=renderer.getContext()
 const samples=gl.getInternalformatParameter(gl.RENDERBUFFER,gl.RGBA16F,gl.SAMPLES)
 if(!samples.includes(4))return null
 const ao=new N8AOPass(scene,camera,innerWidth,innerHeight)
 ao.beautyRenderTarget.samples=4
 ao.setQualityMode('Medium')
 Object.assign(ao.configuration,{aoRadius:4.2,intensity:3.6,distanceFalloff:1.35,color:new T.Color(0x332216),gammaCorrection:true,halfRes:true})
 ao.renderToScreen=true
 const size=new T.Vector2()
 return {
  prepare(){
   // Compile against the *linear* target that N8AO will actually bind,
   // in parallel with the courtyard walk. Restore before yielding.
   const old=renderer.getRenderTarget()
   const compiling=[]
   const ortho=new T.OrthographicCamera()
   const quad=new T.Scene()
   const geometry=new T.BufferGeometry()
   for(const pass of [ao.depthDownsampleQuad,ao.effectShaderQuad,ao.poissonBlurQuad,ao.accumulationQuad]){
    if(pass?.material)quad.add(new T.Mesh(geometry,pass.material))
   }
   try{
    renderer.setRenderTarget(ao.beautyRenderTarget)
    compiling.push(renderer.compileAsync(scene,camera),renderer.compileAsync(quad,ortho))
   }finally{renderer.setRenderTarget(old)}
   const output=new T.Scene()
   output.add(new T.Mesh(geometry,ao.effectCompositerQuad.material))
   compiling.push(renderer.compileAsync(output,ortho))
   return Promise.all(compiling).finally(()=>geometry.dispose())
  },
  resize(){
   renderer.getDrawingBufferSize(size)
   ao.setSize(size.x,size.y)
  },
  render(d){
   ao.configuration.aoRadius=T.MathUtils.clamp(d*.025,.63,9)
   ao.render(renderer)
  }
 }
}
