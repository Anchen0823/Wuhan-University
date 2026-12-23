// One retry for a stalled edge connection. An active slow transfer extends
// its own deadline. Reusing the same URL also reuses any matching preloads.
export async function download({url,bytes},onProgress){
 for(let attempt=0;attempt<2;attempt++){
  const controller=new AbortController()
  let timer
  const arm=(delay=22000)=>{
   clearTimeout(timer)
   timer=setTimeout(()=>controller.abort(),delay)
  }
  try{
   arm(attempt?22000:7500)
   const res=await fetch(url,{signal:controller.signal,cache:attempt?'reload':'default'})
   if(!res.ok)throw Error(url+' HTTP '+res.status)
   arm()
   const reader=res.body.getReader(),data=new Uint8Array(bytes)
   let pos=0
   for(;;){
    const {value,done}=await reader.read()
    if(done)break
    arm()
    data.set(value,pos)
    pos+=value.byteLength
    onProgress?.(pos)
   }
   if(pos!==bytes)throw Error(url+' incomplete')
   return data.buffer
  }catch(error){
   controller.abort()
   if(attempt)throw error
   await new Promise(resolve=>setTimeout(resolve,380))
  }finally{clearTimeout(timer)}
 }
}
