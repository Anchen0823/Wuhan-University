import {download} from './request.js'

const assets=__CAMPUS_ASSETS__
const groups={
 hill:['hill','library','sakura'],gate:['gate'],axis:['hall','field','science','museum','gym'],
 modern:['cs','zall','zhenhua','lei'],west:['c4','west-lab','west-road','w104218601','w104218615','w505746697','w104218575'],
 lake:['xinghu','grove','stonegarden','w1444077815','w1495928504'],
 street:['lake-road','coffee','w1495976334','w1495976335'],track:['zhuyuan','it-library','liesmars','w306407524']
}
const areas={
 west:['west','canopy','info'],lake:['lake','canopy','info'],street:['street','canopy','info'],
 track:['track','info','canopy'],it:['info','west','track','canopy'],all:['info','hill','axis'],
 arts:['hill','axis','modern'],eng:['windows'],med:['windows'],luojia:['hill','axis']
}
const nearby={
 hill:['axis','windows'],axis:['hill','windows'],gate:['modern','windows'],modern:['gate','windows'],
 west:['street','lake','track'],street:['lake','track','west'],lake:['street','track','west'],
 track:['street','lake','west'],it:['street','lake'],arts:['gate','windows'],luojia:['windows'],
 all:['windows','gate','modern','track','west','canopy','street','lake']
}
function district(p){
 for(const [key,ids] of Object.entries(groups))if(ids.includes(p.id))return key
 if(p.ring)return p.area==='信息学部'?region(p.look[0],p.look[1]):'windows'
 return areas[p.id]?p.id:'hill'
}
function region(x,y){
 if(y< -740&&y> -1490&&x< -120){
  if(x< -743)return 'west'
  if(x> -488)return 'track'
  return y> -1114?'street':'lake'
 }
 if(y>1300)return 'windows'
 if(x< -527&&y<300)return y< -414?'gate':'modern'
 return y>165?'hill':'axis'
}
const needed=key=>areas[key]||[key]
const idle=fn=>window.requestIdleCallback?requestIdleCallback(fn,{timeout:950}):setTimeout(fn,120)

// One promise per asset, including jumps to a district already in flight.
// Attach each GLB exactly once. A failed district never takes down the base.
export function streamCampus(attach,notice,byCourt=()=>false){
 // Load the GLB parser and meshopt decoder only when the map is needed.
 const pending=new Map(),done=new Set(),failed=new Set()
 let trees,active,queue=[],busy=false
 const saveData=navigator.connection?.saveData
 async function fetchAsset(key,onProgress){
  const bytes=download(assets[key],onProgress)
  if(key==='groves')return JSON.parse(new TextDecoder().decode(await bytes))
  const [{loader},data]=await Promise.all([import('./glb.js'),bytes])
  return loader.parseAsync(data,'./')
 }
 function ensure(key,onProgress){
  if(done.has(key))return Promise.resolve()
  if(!pending.has(key)){
   const task=fetchAsset(key,onProgress).then(async file=>{
    if(key!=='groves')await attach(file,await trees,key)
    done.add(key)
    failed.delete(key)
    return key==='groves'?file:undefined
   }).finally(()=>pending.delete(key))
   pending.set(key,task)
  }
  return pending.get(key)
 }
 function report(key,error){
  failed.add(key)
  console.warn('District unavailable',key,error)
  if(needed(active).includes(key))notice('此区域加载失败，重新点选可重试')
 }
 function pump(){
  // The lake and shops are hundreds of metres beyond the dormitory.
  // Keep the queue and resume it on approach or explicit navigation.
  if(busy||saveData||!queue.length||active==='west'&&byCourt())return
  busy=true
  idle(async()=>{
   const key=queue.shift()
   if(key&&!done.has(key)&&!failed.has(key)){
    try{await ensure(key)}catch(error){report(key,error)}
   }
   busy=false
   pump()
  })
 }
 function focus(key){
  active=key
  const batch=needed(key).filter(k=>!done.has(k))
  queue=nearby[key]?.slice()||[]
  const label=document.getElementById('loadingArea')
  label.hidden=!batch.length
  Promise.allSettled(batch.map(k=>ensure(k).catch(e=>report(k,e)))).then(()=>{
   if(active!==key)return
   label.hidden=true
   pump()
  })
 }
 return {
  async boot(place,progress,waitForArea=false){
   const key=active=district(place)
   const initial=['groves','campus',...needed(key)]
   const bytes=initial.reduce((n,k)=>n+assets[k].bytes,0)
   const counts={}
   let booting=true
   const load=k=>{
    const update=n=>{
     if(!booting)return
     counts[k]=Math.max(counts[k]||0,n)
     progress(4+84*Object.values(counts).reduce((a,b)=>a+b,0)/bytes)
    }
    return ensure(k,update).then(v=>{update(assets[k].bytes);return v})
   }
   if(!done.has('groves'))trees=load('groves')
   const base=Promise.all([trees,load('campus')])
   const details=Promise.all(needed(key).map(k=>load(k).catch(e=>report(k,e))))
   await base
   // Keep a fast first view intact. A late district can join the live scene
   // via the same pending promise and spatial index used for normal navigation.
   let timer
   if(waitForArea)await details
   else await Promise.race([details,new Promise(resolve=>{timer=setTimeout(resolve,850)})])
   clearTimeout(timer)
   booting=false
  },
  select(place){focus(district(place))},
  suspend(){queue=[]},
  move(x,y,distance){
   if(queue.length&&!busy)pump()
   const key=distance>1400?'all':region(x,y)
   if(key!==active&&needed(key).some(k=>!done.has(k)&&!failed.has(k)))focus(key)
  }
 }
}
