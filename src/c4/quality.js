// Keep this pure and self-contained. Vite inlines it after the viewport
// meta tag, so the preloaded mesh and the renderer agree on screen size.
export function useLite(){
 let choice=new URL(location.href).searchParams.get('quality')
 if(!choice&&window.__WHU_LOCAL__){
  try{choice=localStorage.getItem('whu.quality')||'full'}catch{choice='full'}
 }
 if(choice==='lite'||choice==='full')return choice==='lite'
 return !!(navigator.connection?.saveData||navigator.deviceMemory<=4||
   matchMedia('(pointer:coarse)').matches||innerWidth<720)
}
