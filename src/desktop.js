import './desktop.css'

const $=id=>document.getElementById(id)
const viewKey='whu.views.v1'
export function bindDesktop({quality,pause,currentView,go,notify}){
 if(!window.__WHU_LOCAL__)return null
 const host=window.chrome.webview
 const send=text=>host.postMessage(text)
 document.body.classList.add('local')
 const qualityButton=document.createElement('button')
 qualityButton.id='quality'
 qualityButton.className='glass'
 qualityButton.title='切换画质，保留当前机位'
 qualityButton.innerHTML='<svg viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.7" aria-hidden="true"><path d="M12 3 2 8l10 5 10-5zM2 12l10 5 10-5M2 16l10 5 10-5"/></svg><span></span>'
 qualityButton.lastChild.textContent=quality==='lite'?'流畅':'精细'
 $('season').before(qualityButton)
 qualityButton.onclick=()=>{
  pause()
  const url=new URL(currentView())
  const value=quality==='lite'?'full':'lite'
  try{localStorage.setItem('whu.quality',value)}catch{}
  url.searchParams.set('quality',value)
  location.replace(url.href)
 }
 const dialog=document.createElement('dialog')
 dialog.id='bookmarks'
 dialog.setAttribute('aria-labelledby','bookmarkTitle')
 dialog.innerHTML=`<div class="dialogTop"><h2 id="bookmarkTitle">我的机位</h2><button title="关闭机位" aria-label="关闭机位">×</button></div>
 <fieldset id="starts"><legend>步行起点</legend></fieldset>
 <form id="saveView"><label for="viewName">当前位置</label><div><input id="viewName" maxlength="36" autocomplete="off" required><button>收藏机位</button></div></form>
 <div id="savedViews"></div>
 <form id="visitView"><label for="viewCode">视角码</label><div><input id="viewCode" maxlength="350" autocomplete="off" spellcheck="false" placeholder="可粘贴其他机位的视角码" required><button>前往</button></div></form>
 <div class="viewActions"><span id="viewStatus" role="status">收藏仅保存在这台电脑上</span><button id="copyView">复制当前视角码</button></div>`
 document.body.append(dialog)
 dialog.querySelector('.dialogTop button').onclick=()=>dialog.close()
 const field=$('viewName'),code=$('viewCode'),list=$('savedViews'),status=$('viewStatus')
 let views=[]
 try{views=JSON.parse(localStorage.getItem(viewKey)||'[]').filter(x=>typeof x?.name==='string'&&typeof x?.code==='string')}catch{}
 let here
 const visit=value=>{
  if(go(value.trim()))dialog.close()
  else status.textContent='请检查视角码或地点名称'
 }
 const starts=[
  ['20 舍院门','#west-road/route@17.4'],
  ['下行台阶','#west-road/route@345'],
  ['星湖路','#lake-road/walk'],
  ['咖啡店','#coffee/walk'],
  ['曲桥上亭前','#xinghu/walk@-579.61,17.8,1153.99,-575.5,18.3,1138.52,56'],
  ['林下石径','#stonegarden/walk'],
  ['竹园西门','#west-road/route@664'],
  ['主席台前','#zhuyuan/walk@-383,14.854,1111,-367,17.7,1107,43']
 ]
 for(const [name,path] of starts){
  const button=document.createElement('button')
  button.textContent=name
  button.onclick=()=>visit('?season='+document.body.dataset.season+path)
  $('starts').append(button)
 }
 const update=(items,message)=>{
  try{
   localStorage.setItem(viewKey,JSON.stringify(items))
   views=items
   status.textContent=message
   render()
  }catch{status.textContent='本地存储空间不足，请先复制视角码'}
 }
 function render(){
  list.replaceChildren()
  for(const [i,item] of views.entries()){
   const row=document.createElement('div')
   const jump=document.createElement('button'),remove=document.createElement('button')
   jump.textContent=item.name
   jump.title='前往'+item.name
   jump.onclick=()=>visit(item.code)
   remove.textContent='移除'
   remove.ariaLabel='移除'+item.name
   remove.onclick=()=>update(views.filter((_,j)=>j!==i),'已移除机位')
   row.append(jump,remove)
   list.append(row)
  }
 }
 $('saveView').onsubmit=event=>{
  event.preventDefault()
  const name=field.value.trim()
  if(!name)return
  update([{name,code:here},...views.filter(v=>v.code!==here)],'已收藏当前视角')
 }
 $('visitView').onsubmit=event=>{event.preventDefault();visit(code.value)}
 $('copyView').onclick=()=>send('copy:'+here)
 $('share').title=$('share').ariaLabel='我的机位 · 收藏、复制或前往'
 $('share').onclick=()=>{
  pause()
  const url=new URL(currentView())
  url.searchParams.delete('quality')
  here=url.search+url.hash
  code.value=here
  field.value=$('place').textContent
  status.textContent='收藏仅保存在这台电脑上'
  render()
  dialog.showModal()
  field.select()
 }
 $('save').title=$('save').ariaLabel='保存到客户端旁的截图文件夹 (Ctrl+S)'
 $('full').hidden=false
 $('full').onclick=()=>send('fullscreen')
 $('full').title=$('full').ariaLabel='切换全屏 (F11)'
 addEventListener('keydown',e=>{
  if(e.key==='F11'){
   e.preventDefault()
   if(!e.repeat)send('fullscreen')
  }
  if(document.querySelector('dialog[open]'))return
  if(e.key==='Escape'&&!document.pointerLockElement&&!e.defaultPrevented)send('escape')
  if(e.ctrlKey&&e.key.toLowerCase()==='s'){e.preventDefault();if(!e.repeat)$('save').click()}
 })
 const help=document.createElement('p')
 help.textContent='本地客户端 · 点击顶部画质按钮切换精细和流畅。按 F11 切换全屏，Ctrl+S 保存场景图片。右侧链环可收藏、复制或粘贴视角码。'
 $('about').querySelector('.dialogTop').after(help)
 for(const link of $('about').querySelectorAll('a')){
  link.title='复制来源网址'
  if(link.classList.contains('more'))link.textContent='复制项目仓库网址'
  link.onclick=e=>{e.preventDefault();send('copy:'+link.href)}
 }
 host.addEventListener('message',event=>{
  const message={copied:'已复制',busy:'剪贴板正忙，请重试',saved:'图片已保存到客户端旁的「截图」文件夹','save-failed':'保存失败，请检查目录写入权限'}[event.data]
  if(!message)return
  const target=document.querySelector('dialog[open]')
  if(target===dialog)status.textContent=message
  else if(target===$('about'))help.textContent=message
  else notify(message)
 })
 send('ready')
 return dialog
}
