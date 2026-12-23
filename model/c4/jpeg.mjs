// Cycles can attach scene paths, camera and time comments even with the
// visible stamp disabled. Only transfer sequential JPEG coding markers and
// the verbatim entropy stream. Unknown structures fail before publication.
const jfif=Buffer.from('ffd8ffe000104a46494600010100000100010000','hex')
export function cleanPlate(input){
 const bytes=Buffer.from(input.buffer,input.byteOffset,input.byteLength)
 const bad=()=>{throw Error('Expected a single baseline Cycles JPEG without trailing data')}
 if(bytes.length<4||bytes.readUInt16BE(0)!==0xffd8)bad()
 const parts=[jfif]
 let pos=2,frame=false
 while(pos+4<=bytes.length){
  const begin=pos
  if(bytes[pos++]!==255)bad()
  const marker=bytes[pos++]
  const size=bytes.readUInt16BE(pos)
  if(size<2||pos+size>bytes.length)bad()
  pos+=size
  if((marker>=0xe0&&marker<=0xef)||marker===0xfe)continue
  if(marker===0xc0){
   if(frame||bytes[begin+4]!==8)bad()
   frame=true
  }else if(marker===0xda){
   if(!frame)bad()
   while(pos<bytes.length){
    if(bytes[pos++]!==255)continue
    const code=bytes[pos++]
    if(code===0||(code>=0xd0&&code<=0xd7))continue
    if(code!==0xd9||pos!==bytes.length)bad()
    parts.push(bytes.subarray(begin))
    return Buffer.concat(parts)
   }
   bad()
  }else if(![0xc4,0xdb,0xdd].includes(marker))bad()
  parts.push(bytes.subarray(begin,pos))
 }
 bad()
}
