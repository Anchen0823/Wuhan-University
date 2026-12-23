import {wheelTracks} from './c4/east-road.js'
import {inverse as inCourt} from './c4/frame.js'
import {sportsFinish} from './playing-surface.js'
import * as T from 'three'
import {rainUniforms,rainInputs,puddles} from './rain.js'
import {season} from './xinghu.js'
import {cloud,weathering,bootPrint,pit,pbrUniforms,detailed,atGrade,detailUniforms,snowShader} from './surface-kit.js'

// The model and its windows share the C4 sky. Its azimuth includes the
// courtyard's rotation relative to the east, up, south world frame.
const daylight=`
 uniform sampler2D hemisphere;
 vec3 skyColor(vec3 r){
  float h=clamp(r.y,0.,1.);
  vec2 st=vec2(.5032787+atan(r.z,r.x)*.15915494,1.-asin(h)*.63661977);
  vec3 clouds=textureLod(hemisphere,st,0.).rgb;
  vec3 sky=mix(vec3(.587,.674,.751),clouds,smoothstep(-.08,.24,h));
  vec3 dusk=mix(vec3(.635,.682,.793),vec3(.183,.236,.386),1.-exp(-3.63*h));
  dusk*=.83+.41*dot(clouds,vec3(.24,.62,.14));
  return mix(sky,dusk,winter);
 }
`
export function skyline(scene){
 const sky=new T.Mesh(new T.SphereGeometry(7600,32,16),new T.ShaderMaterial({
  uniforms:{winter:season,hemisphere:cloud},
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
 sky.layers.enable(1)
 sky.layers.enable(2)
 sky.renderOrder=100
 scene.add(sky)
 return sky
}

// Keep the pattern fixed to the stone even as the camera moves.
export function surface(mat,isTree=false){
 const lake=mat.name==='Lake'
 const glass=mat.name==='Glazing'||mat.name==='CarPaint'
 const key=mat.name
 const snow=isTree||['Paint','Stone','Tile','Cladding','Granite','Track','Foliage','Fabric','Timber','Metalwork','Relief','Terrace','Tread','Deck','FootSlab','CarPaint'].includes(key)
 const coat=isTree||key==='Foliage'?'.91':key==='Track'?'.971':key==='Relief'?'.908':'.828'
 const asphalt=key==='Bitumen'
 const field=key==='Track'&&!!mat.map
 const wet=key==='Paving'||key==='Bitumen'
 const lamp={LampStrip:2.1,Lantern:5.3,SignLit:1.9,WindowLight:.87,Lettering_fff9ea:1.52}[key]
 if(key==='Showcase'){
  mat.transparent=true
  mat.opacity=.272
  mat.depthWrite=false
 }
 const detail=detailed(key),grade=atGrade(key)
 const grain='.09'
 const code=detail?'':lake?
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
 const tidal=key==='Revetment'||key==='Pontoon'
 const variant=[isTree,lake,glass,snow&&coat,wet,lamp,detail,grade,field,asphalt,tidal,key==='LampStrip'].join('/')
 mat.customProgramCacheKey=()=>variant
 mat.onBeforeCompile=shader=>{
  shader.uniforms.winter=season
  shader.uniforms.patina=weathering
  if(field)shader.uniforms.pressure=bootPrint
  if(asphalt)shader.uniforms.inCourt={value:inCourt}
  if(detail)detailUniforms(shader,key)
  if(wet)Object.assign(shader.uniforms,rainUniforms)
  if(glass)shader.uniforms.hemisphere=cloud
  shader.vertexShader='varying vec3 pos;\n'+shader.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>
   vec4 w=vec4(transformed,1.);
   #ifdef USE_INSTANCING
    w=instanceMatrix*w;
   #endif
   pos=(modelMatrix*w).xyz;`)
  shader.fragmentShader=`uniform float winter;
  uniform sampler2D patina;
  ${field?'uniform sampler2D pressure;':''}
  ${detail?pbrUniforms:''}
  ${grade?'uniform sampler2D groundCover;':''}
  ${wet?rainInputs:''}
  ${asphalt?'uniform mat4 inCourt;'+wheelTracks:''}
  varying vec3 pos;
  float hashp(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
  float noise3(vec3 p){
   vec3 a=floor(p),f=fract(p);f=f*f*(3.-2.*f);
   vec3 x=vec3(1,0,0),y=x.zxy,z=x.yzx;
   return mix(mix(mix(hashp(a),hashp(a+x),f.x),mix(hashp(a+y),hashp(a+y+x),f.x),f.y),
    mix(mix(hashp(a+z),hashp(a+z+x),f.x),mix(hashp(a+z+y),hashp(a+1.),f.x),f.y),f.z);
  }
  `+shader.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n'+code)
  if(detail||snow)shader.fragmentShader=shader.fragmentShader.replace('#include <normal_fragment_maps>',`
   #include <normal_fragment_maps>
   ${detail?pit:''}
   ${field?sportsFinish:snow?snowShader(coat):''}
   ${asphalt?`
    if(winter>.01 && pos.x< -958.){
     vec2 apron=(inCourt*vec4(pos,1.)).xy;
     float edge=(1.-smoothstep(2.26,3.15,abs(apron.x-33.46)))*
                (1.-smoothstep(23.,33.,abs(apron.y+19.5)));
     float snow=roadSnow(apron)*edge;
     diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.89,.913,.947)*(.84+.33*luma),snow);
     roughnessFactor=mix(roughnessFactor,.82,snow);
    }`:''}
   ${grade?`
    vec2 place=(pos.xz-vec2(-1048.,928.))/vec2(768.,320.);
    vec2 edge=min(place,1.-place);
    float local=smoothstep(0.,.018,min(edge.x,edge.y));
    float contact=texture2D(groundCover,place).r;
    diffuseColor.rgb*=mix(1.,contact,local*smoothstep(.32,.8,worldN.y)*(1.-smoothstep(20.,23.,pos.y)));`:''}`)
  if(wet)shader.fragmentShader=shader.fragmentShader.replace('#include <roughnessmap_fragment>',`
   #include <roughnessmap_fragment>
   roughnessFactor=mix(roughnessFactor,.28,winter);
   diffuseColor.rgb*=1.-.31*winter;`)
   .replace('#include <opaque_fragment>',puddles+'\n#include <opaque_fragment>')
  if(lamp)shader.fragmentShader=shader.fragmentShader.replace('#include <emissivemap_fragment>',`
   #include <emissivemap_fragment>
   ${key==='LampStrip'?'diffuseColor.rgb=mix(vec3(.36,.345,.31),diffuseColor.rgb,winter);':''}
   totalEmissiveRadiance+=diffuseColor.rgb*mix(.05,${lamp},winter)
    *${key==='LampStrip'?'vec3(1.,.71,.49)':'vec3(1.)'};`)
  if(tidal)shader.fragmentShader=shader.fragmentShader.replace('#include <emissivemap_fragment>',`
   #include <emissivemap_fragment>
   float tide=pos.y-14.82+.067*(soil-.44);
   float soaked=1.-smoothstep(.055,.34,tide);
   float moss=(1.-smoothstep(.23,.48,tide))*(.38+.56*soil);
   roughnessFactor=mix(roughnessFactor,.281,soaked);
   diffuseColor.rgb*=mix(vec3(1.),vec3(.37,.52,.27),moss);
   float cone=exp(-2.8*max(0.,1.09-tide));
   totalEmissiveRadiance+=winter*vec3(1.,.483,.093)*cone*(.52+.63*soil)
       *(.23+diffuseColor.rgb*3.)*(1.-soaked*.75);`)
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

