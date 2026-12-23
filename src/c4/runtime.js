import {baseDorm,courtyard,distanceToCourt} from './frame.js'
import {useLite} from './quality.js'

// Keep the original meshes for snow, distant views and load failures. Reuse
// the same camera and renderer in all three cases, including the route player.
export function createDistrict(scene,renderer,redraw,notice){
 const originals=[],lite=document.documentElement.dataset.tier?document.documentElement.dataset.tier==='lite':useLite()
 let district,loading,failed=false,last,integrated=false,inside=false
 const data=document.body.dataset
 data.quality=lite?'lite':'full'
 function register(mesh){
  if(!baseDorm(mesh.name))return
  originals.push(mesh)
  if(integrated)mesh.visible=false
 }
 async function ensure(progress=()=>{},retry=false){
  if(district||failed&&!retry)return district
  if(!loading){
   loading=import('./district.js').then(({loadCourt})=>loadCourt(scene,renderer,lite,progress))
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
  if(!district&&!winter&&!moving&&distance<113&&!failed&&!loading)ensure()
  const near=!!district&&!winter&&distance<(integrated?167:147)
  inside=!!district&&!winter&&(!baseReady||!route&&courtyard(camera.position))
  const state=inside?'courtyard':near?'integrated':'campus'
  if(last!==state){
   data.view=last=state
   integrated=near&&!inside
   for(const mesh of originals)mesh.visible=!integrated&&(mesh.material.name!=='SnowCap'||winter)
   renderer.shadowMap.needsUpdate=true
  }
  district?.update(camera,inside,near,linear)
  return inside
 }
 return {ensure,render,register,lite,get walker(){return district?.walker},
  get inside(){return inside},get failed(){return failed}}
}
