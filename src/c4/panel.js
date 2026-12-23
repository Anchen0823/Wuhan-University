import './panel.css'

const $=id=>document.getElementById(id)
const assets=__COURT_ASSETS__
export function courtPanel(controls,choose,pause){
 const panel=$('courtPanel'),reveal=$('reveal'),wipe=$('wipe')
 const buttons=[...$('shots').children]
 const keys=['daylight','shelter','courtyard','windows','east']
 let current=0
 function preview(i){
  current=i
  buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(j===i)))
  reveal.classList.toggle('compare',i===0)
  $('newCourt').src=assets[keys[i]].url
  if(!i)$('oldCourt').src=assets.original.url
  $('shotHint').textContent=i===0?'拖动对照同机位的两次离线渲染。':
   i===3?'离线特写，漫游时从窗下仰望。':i===4?'从楼上俯看院角。漫游从车棚前的地面开始。':'离线渲染，漫游光影略有不同。'
  $('stand').textContent=i===4?'到楼下看看':'进入此机位'
 }
 $('angles').onclick=()=>{
  pause()
  preview(current)
  panel.showModal()
 }
 buttons.forEach((b,i)=>b.onclick=()=>preview(i))
 $('stand').onclick=()=>{
  panel.close()
  choose(current)
 }
 wipe.oninput=()=>reveal.style.setProperty('--split',wipe.value+'%')
 const pad=$('pad'),knob=pad.firstElementChild
 let pointer=null
 function move(e){
  if(pointer!==e.pointerId)return
  const r=pad.getBoundingClientRect(),s=.32*r.width
  controls.stick.set((e.clientX-r.left-r.width/2)/s,(e.clientY-r.top-r.height/2)/s).clampLength(0,1)
  knob.style.transform='translate('+s*controls.stick.x+'px,'+s*controls.stick.y+'px)'
 }
 function release(){
  pointer=null
  controls.stick.set(0,0)
  knob.style.transform=''
 }
 pad.onpointerdown=e=>{
  if(e.button!==0||pointer!==null)return
  controls.interrupt()
  pointer=e.pointerId
  pad.setPointerCapture(pointer)
  move(e)
 }
 pad.onpointermove=move
 pad.onlostpointercapture=release
 addEventListener('blur',release)
}
