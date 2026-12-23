import {baseDorm,courtyard,distanceToCourt} from './frame.js'
import {gate} from './gate.js'
import {useLite} from './quality.js'
import {loadCourt} from './district.js'

// The high detail pair shares one floor and set of collision shapes in
// both seasons. Preserve the original blocks for distant views and fallback.
export function createDistrict(scene,renderer,redraw,notice){
 const originals=[],lite=document.documentElement.dataset.tier?document.documentElement.dataset.tier==='lite':useLite()
 let district,loading,failed=false,last,integrated=false,inside=false
 const data=document.body.dataset
 const door=gate(renderer,lite)
 data.quality=lite?'lite':'full'
 function register(mesh){
  if(!baseDorm(mesh.name))return
  originals.push(mesh)
  if(integrated)mesh.visible=false
 }
 async function ensure(progress=()=>{},retry=false){
  if(district||failed&&!retry)return district
  if(!loading){
   loading=loadCourt(scene,renderer,lite,progress)
    .then(result=>{
     district=result
     failed=false
     redraw()
     return result
    }).catch(error=>{
     failed=true
     console.warn('Courtyard unavailable',error)
     notice('庭院细节暂未载入，继续用校园模型游览')
    }).finally(()=>{loading=null})
  }
  return loading
 }
 function render(camera,winter,baseReady,linear,moving,route){
  const distance=distanceToCourt(camera.position)
  if(!district&&!moving&&distance<113&&!failed&&!loading)ensure()
  const near=!!district&&distance<(integrated?167:147)
  inside=!!district&&(!baseReady||!route&&!door.leaving&&courtyard(camera.position))
  if(door.leaving&&district&&baseReady&&near)door.render(district,camera,winter)
  const state=inside?'courtyard':near?'integrated':'campus'
  if(last!==state){
   data.view=last=state
   integrated=near&&!inside
   for(const mesh of originals)mesh.visible=!integrated&&(mesh.material.name!=='SnowCap'||winter)
   renderer.shadowMap.needsUpdate=true
  }
  district?.update(camera,inside,near,linear,winter)
  return inside
 }
 return {ensure,render,register,lite,door,get walker(){return district?.walker},
  get inside(){return inside},get failed(){return failed}}
}
