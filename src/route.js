import points from './west-route.json' with {type:'json'}
import {eyeHeight} from './pedestrian.js'

const clamp=(v,a,b)=>Math.min(b,Math.max(a,v))
const at=[0]
for(let i=1;i<points.length;i++){
 const [x,y]=points[i-1]
 at.push(at[i-1]+Math.hypot(points[i][0]-x,points[i][1]-y))
}
export const length=at.at(-1)
export function nearest(x,y){
 let distance=0,best=Infinity
 for(let i=1;i<points.length;i++){
  const [a,b]=points[i-1],[c,d]=points[i]
  const t=clamp(((x-a)*(c-a)+(y-b)*(d-b))/(at[i]-at[i-1])**2,0,1)
  const gap=(x-a-t*(c-a))**2+(y-b-t*(d-b))**2
  if(gap<best){best=gap;distance=at[i-1]+(at[i]-at[i-1])*t}
 }
 return distance
}
const stops=[
 [0,'20 舍庭院'],[21,'宿舍东侧'],[57,'实验楼北侧'],[128,'西区球场旁'],[155,'体育馆南侧'],
 [253,'西区教学楼旁'],[311,'21 舍南侧'],[345,'下行台阶'],[357,'星湖三路'],[401,'星湖路西段'],
 [478,'星湖路林荫道'],[542,'星湖北岸'],[607,'2 舍旁'],[649,'竹园操场西侧']
]
export function sample(distance){
 const d=clamp(distance,0,length)
 let a=0,b=at.length-1
 while(b-a>1){
  const m=(a+b)>>1
  if(at[m]<d)a=m
  else b=m
 }
 const t=(d-at[a])/(at[b]-at[a])
 return points[a].map((v,j)=>v+(points[b][j]-v)*t)
}

// Ground-following eye, smoothed heading. Use a short baseline around bends
// so that the view also looks down the narrow passage beside the dorms.
export function along(distance,aspect,surface,heading=0,pitch=0,moving=false){
 const [x,y,h]=sample(distance)
 const [a,b,u]=sample(distance-2.8),[c,d,v]=sample(distance+6.5)
 const support=(x,y,h)=>{
  const t=surface?.(x,-y)
  return Number.isFinite(t)?t:h+.08
 }
 const level=support(x,y,h)
 // Short, symmetric suspension across changes in grade. It is distance
 // based so even fast playback and seeking never overshoot a stair.
 const side=s=>support(...sample(distance+s))
 const rise=clamp((side(-.31)+side(.31)-2*level)*.28,-.09,.09)
 const eye=level+eyeHeight+rise+(moving ? .012*Math.sin(distance*8.1) : 0)
 const yaw=Math.atan2(c-a,b-d)+heading
 const tilt=clamp(pitch+Math.atan2(.71*(v-u),Math.hypot(c-a,d-b))-.021,-1.46,1.46)
 const span=16*Math.cos(tilt)
 return [x,eye,-y,x+Math.sin(yaw)*span,eye+16*Math.sin(tilt),-y+Math.cos(yaw)*span,
         clamp(53/Math.min(1,aspect),53,82)]
}

export function routePanel({seek,close}){
 const $=id=>document.getElementById(id)
 const card=$('routePanel'),slider=$('routeSlider'),play=$('routePlay')
 let distance=0,running=false,rate=1.5,manualX,manualY
 const h=points.map(p=>p[2]),min=Math.min(...h),max=Math.max(...h)
 const y=z=>34-(z-min)*29/(max-min)
 const line=at.map((d,i)=>(i?'L':'M')+(d/length*600).toFixed(2)+' '+y(h[i]).toFixed(2)).join('')
 $('routeLine').setAttribute('d',line)
 $('routeFill').setAttribute('d',line+'V40H0Z')
 slider.max=String(length)
 const run=on=>{
  running=on
  play.setAttribute('aria-label',on?'暂停漫游':'播放漫游')
  play.setAttribute('aria-pressed',String(on))
  play.querySelector('path').setAttribute('d',on?'M6 4h4v16H6zM14 4h4v16h-4z':'M6 3.5 20 12 6 20.5Z')
 }
 function update(d,travel=false,manual=false){
  distance=clamp(d,0,length)
  slider.value=distance
  const [,name]=stops.findLast(([s])=>s<=distance)
  const delta=sample(distance)[2]-h[0]
  const grade=sample(distance+4)[2]-sample(distance-4)[2]
  const slope=grade>.13?'上坡':grade<-.13?'下坡':'平缓'
  $('routeLabel').textContent=manual?'自由行走 · '+name:name
  $('routeDist').textContent=Math.round(distance)+' / '+Math.round(length)+' m'
  const offset=Math.abs(delta)<.05?0:delta
  $('routeGrade').textContent=manual?'播放回到路线':slope+' · '+(offset>0?'+':'')+offset.toFixed(1)+' m'
  slider.setAttribute('aria-valuetext',name+'，'+Math.round(distance)+' 米，'+slope)
  $('routeCursor').style.left=distance/length*100+'%'
  if(!manual){manualX=manualY=undefined;seek(distance,travel)}
  if(distance>=length)run(false)
 }
 slider.oninput=()=>{run(false);update(Number(slider.value))}
 play.onclick=()=>{
  if(manualX!==undefined){
   if(distance>=length)distance=0
   seek(distance,false,true)
   manualX=manualY=undefined
  }else if(distance>=length)update(0)
  run(!running)
 }
 $('routeSpeed').onclick=()=>{
  rate=rate===4?8:rate===8?1.5:4
  $('routeSpeed').textContent=rate+' m/s'
 }
 $('routeClose').onclick=close
 return {
  start(d,auto,manual=false){
   card.hidden=false
   document.body.classList.add('on-route')
   update(d,false,manual)
   run(auto&&distance<length)
  },
  track(x,y){
   if(manualX!==undefined&&Math.hypot(x-manualX,y-manualY)<.32)return
   manualX=x;manualY=y
   update(nearest(x,y),false,true)
  },
  hide(){
   manualX=manualY=undefined
   card.hidden=true
   document.body.classList.remove('on-route')
   run(false)
  },
  pause:()=>run(false),
  tick(step){if(running&&!document.hidden)update(distance+step*rate,true)},
  get distance(){return distance},
  get running(){return running}
 }
}
