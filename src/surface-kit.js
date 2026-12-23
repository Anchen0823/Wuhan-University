import * as T from 'three'

// Loaded with the campus instead of the initial courtyard. Leaving the
// texture objects in the uniforms permits a map to arrive after a mesh.
const maps={road:{},limestone:{},aggregate:{},render:{},patina:{},sky:{},cover:{},pressure:{}}
export const cloud=maps.sky
export const weathering=maps.patina
export const bootPrint=maps.pressure

// Standing in the court only needs one small winter mask. Share an
// in-flight request with the gate preloader when leaving the court.
const requests=new Map()
function loadMap(key,renderer,lite){
 if(requests.has(key))return requests.get(key)
 const src='./surfaces/'+key+'.webp'
 const load=async()=>{
  if(typeof createImageBitmap==='function'){
   try{
    const file=await fetch(src)
    if(!file.ok)throw Error('Material '+key+' unavailable')
    // Decode off the render thread. ImageBitmap bypasses WebGL unpack
    // flags, so do the orientation and colour handling here.
    const bitmap=await createImageBitmap(await file.blob(),{
     imageOrientation:key==='sky'||key==='cover'?'none':'flipY',
     premultiplyAlpha:'none',colorSpaceConversion:'none',
     ...(key==='cover'&&lite?{resizeWidth:3072,resizeHeight:1280,resizeQuality:'high'}:{})
    })
    const t=new T.Texture(bitmap)
    t.flipY=false
    t.needsUpdate=true
    return t
   }catch{/* Keep the image path on WebViews without bitmap decoding. */}
  }
  return new T.TextureLoader().loadAsync(src)
 }
 const task=load().then(t=>{
  t.wrapS=T.RepeatWrapping
  if(key==='sky'){
   t.colorSpace=T.SRGBColorSpace
   t.flipY=false
  }else if(key==='cover'){
   t.wrapS=T.ClampToEdgeWrapping
   t.flipY=false
  }else{
   t.wrapT=T.RepeatWrapping
   t.anisotropy=Math.min(lite?2:6,renderer.capabilities.getMaxAnisotropy())
  }
  maps[key].value=t
 }).catch(error=>{requests.delete(key);throw error})
 requests.set(key,task)
 return task
}
export const loadPressure=(renderer,lite)=>loadMap('pressure',renderer,lite)
export const loadSurfaces=(renderer,lite)=>Promise.all(Object.keys(maps).map(k=>loadMap(k,renderer,lite)))

// Decode WebP ahead of time and spread the one-time GPU uploads over the
// approach, especially the large ground-contact atlas.
export async function primeSurfaces(renderer,nextFrame,extra){
 const surfaces=Object.values(maps).map(m=>m.value).concat(extra)
 for(const t of new Set(surfaces)){
  if(!t)continue
  await nextFrame()
  renderer.initTexture(t)
 }
}

// Base colour always comes from the model, including painted pitch lines.
// Per material: tile in metres, grain amplitude, bump strength, patina.
const definitions={
 Bitumen:['road',3.8,1.45,.68,.38],
 FootSlab:['aggregate',2.47,1.22,.59,.43],
 Marking:['road',3.29,1.49,.54,.43],
 Drain:['aggregate',.72,.83,.51,.51],
 Granite:['limestone',2.12,1.03,.4,.27],
 Terrace:['limestone',2.35,1.25,.36,.39],
 Terracotta:['render',1.43,.39,.127,.19],
 Stone:['aggregate',3.7,.98,.58,.34],
 Tread:['aggregate',3.25,.91,.31,.42],
 Deck:['limestone',2.9,1.13,.53,.45],
 Revetment:['aggregate',1.25,1.36,.78,.65],
 Pontoon:['aggregate',2.18,1.05,.55,.41],
 Paving:['aggregate',3.13,1.33,.55,.44],
 Track:['road',2.72,1.03,.38,.19],
 Relief:['aggregate',5.2,1.55,.56,.58],
 Cladding:['render',2.68,.76,.24,.37],
 Brick:['render',1.62,.92,.42,.24],
 Paint:['render',1.97,.54,.13,.24],
 Timber:['aggregate',2.63,.69,.27,.23],
 Tile:['render',1.8,.67,.28,.22],
 Fabric:['render',1.62,.37,.17,.19],
 SnowCap:['render',1.72,.55,.48,.21]
}
export const detailed=key=>!!definitions[key]
export const atGrade=key=>['Bitumen','Marking','Drain','FootSlab','Stone','Paving','Granite','Terrace','Track','Relief','Deck','Tread'].includes(key)
export function detailUniforms(shader,key){
 const [name,...settings]=definitions[key]
 shader.uniforms.finish=maps[name]
 if(atGrade(key))shader.uniforms.groundCover=maps.cover
 shader.uniforms.finishScale={value:new T.Vector4(...settings)}
}

// Dominant projection keeps grout at a fixed scale even across hundreds of
// quantised and instanced meshes with no UVs. Slopes are stored in chroma.
export const pbrUniforms=`
 uniform vec4 finishScale;
 uniform sampler2D finish;
`
export const pit=`
 vec3 worldN=inverseTransformDirection(normal,viewMatrix);
 vec3 major=abs(worldN);
 vec3 axisS=major.x>max(major.z,major.y)?vec3(0.,0.,1.):vec3(1.,0.,0.);
 vec3 axisT=major.y>=max(major.x,major.z)?vec3(0.,0.,1.):vec3(0.,1.,0.);
 vec2 flatCoord=vec2(dot(pos,axisS),dot(pos,axisT));
 vec2 fineUV=flatCoord/finishScale.x;
 vec3 texel=texture2D(finish,fineUV).rgb;
 float luma=dot(texel,vec3(.299,.587,.114));
 vec2 slope=texel.rb-vec2(luma);
 vec2 patchCoord=mat2(.628,.772,-.772,.628)*flatCoord*.101;
 float soil=dot(texture2D(patina,patchCoord).rgb,vec3(.3,.59,.11));
 float micro=1.-smoothstep(.11,.65,length(fwidth(pos)));
 float stains=(soil-.5)*finishScale.w;
 diffuseColor.rgb*=clamp(1.+(luma-.5)*finishScale.y+stains,.38,1.73);
 float facingUp=clamp(worldN.y,0.,1.);
 vec3 perturbed=worldN+finishScale.z*micro*(slope.x*axisS+slope.y*axisT);
 normal=normalize(mat3(viewMatrix)*perturbed);
 roughnessFactor=clamp(roughnessFactor+.34*(luma-.5)+stains*.46,.095,1.);
`

export const snowShader=coat=>`
 if(winter>.01){
  vec3 nWorld=inverseTransformDirection(normal,viewMatrix);
  vec2 field=(pos.xz+vec2(.23,-.57)*pos.y)*mat2(.912,.411,-.411,.912);
  vec2 drift=texture2D(patina,field*.0473).rg-.5;
  float clump=texture2D(patina,field*.317+drift*.14).g;
  float slush=texture2D(patina,(field*.813+drift*.19)*mat2(.814,.56,-.56,.814)).g;
  float powder=clamp(.47+.6*drift.y+.58*(clump-.46)+.47*(slush-.5),0.,1.);
  float cover=smoothstep(${coat}-.058,${coat}+.126,nWorld.y+.68*(powder-.44));
  vec3 snow=vec3(.83,.869,.939)*(.9+.16*slush+.087*drift.x);
  diffuseColor.rgb=mix(diffuseColor.rgb,snow,cover*.982);
  roughnessFactor=mix(roughnessFactor,.88,cover);
 }`
