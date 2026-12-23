// Delta-coded positions/indices and byte attributes, kept planar for download.
// Used in both the offline simplifier and the browser. Offsets are word-aligned.
export function readCourt(buffer){
 const length=new DataView(buffer).getUint32(0,true)
 const meta=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,4,length)))
 const start=(length+7)&~3
 function decode({n,k,s,a,b,off}){
  let cursor=start+off
  function block(Type,count){
   const view=new Type(buffer,cursor,count)
   cursor=(cursor+view.byteLength+3)&~3
   return view
  }
  const q=block(Uint16Array,n*3),rgb=block(Uint8Array,n*3),ao=block(Uint8Array,n*2)
  const delta=block(s===2?Int16Array:Int32Array,k)
  const position=new Float32Array(3*n),color=new Uint8Array(3*n),light=new Uint8Array(2*n)
  const indices=n>65535?new Uint32Array(k):new Uint16Array(k)
  for(let d=0;d<3;d++){
   let acc=0
   for(let j=0;j<n;j++){
    acc=(acc+q[n*d+j])&65535
    position[3*j+d]=a[d]+b[d]*(acc/65535)
    color[3*j+d]=rgb[n*d+j]
    if(d<2)light[2*j+d]=ao[n*d+j]
   }
  }
  for(let j=0,sum=0;j<k;j++){
   sum+=delta[j]
   if(sum<0||sum>=n)throw Error('Invalid courtyard geometry')
   indices[j]=sum
  }
  return {position,color,light,indices}
 }
 return {meta,decode}
}
