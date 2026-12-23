import {findPlaces,locations,districts,indexOf,tourSize} from './directory.js'

const $=id=>document.getElementById(id)
const guide=$('guide'),search=$('search'),list=$('list'),map=$('map')
// Same projection and viewBox as model/guide.py.
const position=(el,x,y)=>{
 el.style.left=((207+x*.064)/380*100)+'%'
 el.style.top=((143-y*.06)/240*100)+'%'
}

export function createGuide({choose,move}){
 const filters=$('filters')
 let scope='tour',current=0,mode='',result=[],cursor=-1
 function render(){
  const hasQuery=!!search.value.trim(),full=hasQuery||scope!=='tour'
  result=findPlaces(search.value,scope)
  cursor=-1
  guide.classList.toggle('expanded',full)
  for(const b of filters.children)b.setAttribute('aria-pressed',String(b.dataset.scope===scope))
  $('matches').textContent=full?result.length+' 个结果':'精选导览 · '+tourSize+' 站'
  $('hint').textContent=full?(matchMedia('(pointer:coarse)').matches?'点选地点前往':'回车前往 · ↑ ↓ 选择'):'点地图可定位'
  list.replaceChildren()
  if(!result.length){
   const empty=document.createElement('p')
   empty.className='empty'
   empty.textContent='没有匹配的地点。试试简短的楼名，或切换学部。'
   list.append(empty)
  }
  for(const {i,name,mode:view} of result){
   const p=locations[i],b=document.createElement('button')
   b.type='button'
   b.dataset.place=i
   const active=i===current&&(!view||view===mode)
   b.classList.toggle('active',active)
   b.setAttribute('aria-pressed',String(active))
   const number=document.createElement('i'),title=document.createElement('span')
   number.textContent=i<tourSize?String(i+1).padStart(2,'0'):''
   if(i>=tourSize)number.className='mapPoint'
   title.textContent=full?name:p.short
   b.append(number,title)
   if(p.walk||view){
    const mark=$('viewpoint').querySelector('svg').cloneNode(true)
    mark.classList.add('views')
    b.append(mark)
    b.title=view?'直接查看特写':'可切换地面视角'
   }
   if(full){
    const sub=document.createElement('small')
    sub.textContent=p.area
    b.append(sub)
   }
   b.onclick=()=>{guide.close();choose(i,view)}
   list.append(b)
  }
  list.scrollTop=0
  if(hasQuery&&result.length)selectRow(0)
 }
 function selectRow(n){
  if(!result.length)return
  list.children[cursor]?.classList.remove('pointing')
  cursor=(n+result.length)%result.length
  const b=list.children[cursor]
  b.classList.add('pointing')
  b.scrollIntoView({block:'nearest'})
 }
 const scopes=[['tour','精选'],['all','全部'],...districts.map(d=>[d,d.slice(0,2)])]
 for(const [id,title] of scopes){
  const b=document.createElement('button')
  b.dataset.scope=id;b.textContent=title
  b.onclick=()=>{
   scope=id
   if(id==='tour')search.value=''
   render()
  }
  filters.append(b)
 }
 for(const [id,x,y] of [['arts',-232,-132],['eng',-337,640],['it',-541,-1110],['med',-998,1840],['luojia',478,-315]]){
  const i=indexOf(id),b=document.createElement('button')
  b.textContent=locations[i].short;b.dataset.place=i
  if(['med','eng','luojia'].includes(id))b.className='east'
  position(b,x,y)
  b.onclick=()=>{guide.close();choose(i,'')}
  map.append(b)
 }
 map.onclick=e=>{
  if(e.target.closest('button'))return
  const rect=map.getBoundingClientRect()
  const x=((e.clientX-rect.left)/rect.width*380-207)/.064
  const y=(143-(e.clientY-rect.top)/rect.height*240)/.06
  if(x< -1800||x>1440||y< -1590||y>2250){
   $('hint').textContent='请点校区内的位置'
   return
  }
  guide.close();move(x,y)
 }
 search.addEventListener('input',()=>{
  if(search.value.trim()&&scope==='tour')scope='all'
  if(!search.value.trim()&&scope==='all')scope='tour'
  render()
 })
 search.addEventListener('keydown',e=>{
  if(e.isComposing||e.keyCode===229)return
  if(e.key==='ArrowDown'||e.key==='ArrowUp'){
   e.preventDefault()
   selectRow(cursor<0?(e.key==='ArrowDown'?0:result.length-1):cursor+(e.key==='ArrowDown'?1:-1))
  }
  if(e.key==='Enter'&&result.length){
   e.preventDefault();list.children[Math.max(0,cursor)].click()
  }
 })
 render()
 return (index,view,target,focus)=>{
  current=index;mode=view
  // Always start with the map and an unrestricted search, even after
  // selecting an ordinary building from a different district.
  scope='tour'
  search.value=''
  const mapImage=$('map').querySelector('img')
  if(!mapImage.hasAttribute('src'))mapImage.src=mapImage.dataset.src
  guide.showModal()
  position($('here'),target.x,-target.z)
  render()
  if(focus)search.focus({preventScroll:true})
  else list.querySelector('.active')?.scrollIntoView({block:'nearest'})
 }
}
