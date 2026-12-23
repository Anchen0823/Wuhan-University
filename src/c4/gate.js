import * as T from 'three'
import {FullScreenQuad} from 'three/addons/postprocessing/Pass.js'

// The indoor renderer can start without any GLBs. During the first few
// steps towards the gate, re-render the court from the same changing eye
// over the streamed campus. Never interpolate the player's position or
// reuse a stale frame along an axis of motion.
export function gate(renderer,lite){
 let leaving=false,from=0,previous=0,weight=0
 let layer,quad
 function reset(){
  leaving=false;from=0;previous=0;weight=0
 }
 function prepare(){leaving=true}
 function render(district,camera,winter){
  if(weight>=1)return
  const now=performance.now()
  if(!from)previous=from=now
  weight=Math.min(1,weight+Math.min(52,now-previous)/410)
  previous=now
  if(weight>=1)return
  if(!layer){
   layer=new T.WebGLRenderTarget(1,1,{samples:lite?0:2})
   quad=new FullScreenQuad(new T.RawShaderMaterial({
    uniforms:{room:{value:layer.texture},opacity:{value:1}},
    vertexShader:`attribute vec3 position; attribute vec2 uv; varying vec2 v;
     void main(){v=uv;gl_Position=vec4(position,1.);}`,
    fragmentShader:`precision highp float; varying vec2 v;
     uniform float opacity; uniform sampler2D room;
     void main(){gl_FragColor=vec4(texture2D(room,v).rgb,opacity);}`,
    depthTest:false,depthWrite:false,transparent:true
   }))
  }
  const size=renderer.getDrawingBufferSize(new T.Vector2())
  const scale=Math.min(1,(lite?1100:1650)/Math.max(size.x,size.y))
  layer.setSize(Math.max(1,Math.round(size.x*scale)),Math.max(1,Math.round(size.y*scale)))
  const pending=renderer.shadowMap.needsUpdate
  renderer.shadowMap.needsUpdate=false
  try{
   district.update(camera,true,true,false,winter,layer)
  }finally{
   renderer.setRenderTarget(null)
   renderer.shadowMap.needsUpdate=pending
  }
  quad.material.uniforms.opacity.value=1-T.MathUtils.smootherstep(weight,0,1)
 }
 function overlay(){
  if(!from||weight>=1)return
  const clear=renderer.autoClear
  renderer.autoClear=false
  try{quad.render(renderer)}finally{renderer.autoClear=clear}
 }
 return {prepare,reset,render,overlay,get leaving(){return leaving},
  get fading(){return !!from&&weight<1},get progress(){return weight}}
}
