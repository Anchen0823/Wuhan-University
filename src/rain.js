import * as T from 'three'
import {Reflector} from 'three/addons/objects/Reflector.js'

// A single reflected camera covers the carriageway, kerb and low apron.
// Deeper decks and the lake have different levels and never sample it.
export const rainUniforms={streetMap:{value:null},streetMatrix:{value:new T.Matrix4()},streetWet:{value:0}}
export const rainInputs=`
 uniform sampler2D streetMap;
 uniform mat4 streetMatrix;
 uniform float streetWet;
`

export const puddles=`
 if(streetWet>.001&&worldN.y>.87&&abs(pos.y-16.097)<.152){
  vec4 m=streetMatrix*vec4(pos,1.);
  vec2 st=m.xy/max(.01,m.w);
  vec2 limits=min(st,1.-st);
  float side=smoothstep(.001,.06,min(limits.x,limits.y));
  vec3 V=normalize(cameraPosition-pos);
  float grazing=1.-clamp(dot(V,worldN),0.,1.);
  float fall=1.-smoothstep(41.,87.,distance(pos,cameraPosition));
  float film=smoothstep(.323,.695,soil-.48*(luma-.52));
  vec2 fracture=texture2D(patina,pos.xz*.64).rg-.49;
  vec2 warp=vec2(dot(slope,vec2(.5,.25)),slope.y)+fracture*.17;
  float blur=1.17+(1.-film)*1.37+1.07*(1.-micro);
  st+=clamp(warp,vec2(-.11),vec2(.11))*vec2(.043,.103);
  vec2 dy=vec2(.00081,.0029+.0041*(1.-film));
  vec3 mirrored=.44*textureLod(streetMap,st,blur).rgb;
  mirrored+=.28*(textureLod(streetMap,st+dy,blur).rgb+textureLod(streetMap,st-dy,blur).rgb);
  float reflectivity=.049+.42*pow(grazing,3.4);
  float strength=side*fall*streetWet*(.34+.66*film);
  vec3 darkened=outgoingLight*(1.-.21*film*strength);
  outgoingLight=mix(darkened,mirrored*vec3(.94,.943,.955),strength*reflectivity);
 }`

export function wetStreet(renderer,scene,lite){
 let plane,inverse
 function allocate(){
  plane=new Reflector(new T.PlaneGeometry(),{textureWidth:944,textureHeight:590,multisample:0,clipBias:.0003})
  plane.camera.layers.set(2)
  plane.rotation.x=-Math.PI/2
  plane.position.set(-565,16.093,1101.5)
  plane.updateMatrixWorld()
  inverse=plane.matrixWorld.clone().invert()
  const tex=plane.getRenderTarget().texture
  if(!renderer.extensions.has('EXT_color_buffer_float'))tex.type=T.UnsignedByteType
  tex.generateMipmaps=true
  tex.minFilter=T.LinearMipmapLinearFilter
  rainUniforms.streetMap.value=tex
 }
 return (camera,winter)=>{
  rainUniforms.streetWet.value=0
  const {x,y,z}=camera.position
  if(!winter||lite||y<16.26||y>35||x< -661||x> -476||z<1046||z>1124)return
  if(!plane)allocate()
  camera.updateMatrixWorld()
  // Keep shadow refresh for the primary view. Layer 2 omits every mesh
  // sampling this target, avoiding a framebuffer feedback loop.
  const pending=renderer.shadowMap.needsUpdate
  renderer.shadowMap.needsUpdate=false
  try{plane.onBeforeRender(renderer,scene,camera)}
  finally{renderer.shadowMap.needsUpdate=pending}
  rainUniforms.streetMatrix.value.multiplyMatrices(plane.material.uniforms.textureMatrix.value,inverse)
  rainUniforms.streetWet.value=(1-T.MathUtils.smoothstep(y,23,35))*(1-T.MathUtils.smoothstep(z,1110,1124))
 }
}
