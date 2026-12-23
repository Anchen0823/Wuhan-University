// Keep this pure and self-contained. Vite inlines it after the viewport
// meta tag, so the preloaded mesh and the renderer agree on screen size.
export function useLite(){
 const choice=new URL(location.href).searchParams.get('quality')
 if(choice==='lite'||choice==='full')return choice==='lite'
 return !!(navigator.connection?.saveData||navigator.deviceMemory<=4||
   matchMedia('(pointer:coarse)').matches||innerWidth<720)
}
