// Six JPEG or WebP plates travel together. Each payload
// can be handed to the image decoder without another decompression pass.
export const plateNames=['ground','north','south','probe','sky','film']
export function readMaps(bytes){
 const view=new DataView(bytes)
 if(view.getUint32(0)!==0x57485531)throw Error('Invalid WHU map bundle')
 let start=4+4*plateNames.length
 const maps={}
 for(const [i,name] of plateNames.entries()){
  const size=view.getUint32(4+4*i,true)
  if(!size||start+size>bytes.byteLength)throw Error('Invalid plate size: '+name)
  maps[name]=new Uint8Array(bytes,start,size)
  start+=size
 }
 if(start!==bytes.byteLength)throw Error('Unexpected trailing plate data')
 return maps
}
