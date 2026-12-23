// Desktop distribution contains only the generated public tree. Reject
// local file paths and camera metadata; never print their raw contents.
import {readFile,readdir} from 'node:fs/promises'
import {join,relative} from 'node:path'
import {fileURLToPath} from 'node:url'
import {gunzipSync} from 'node:zlib'
import assert from 'node:assert/strict'
import sharp from 'sharp'

const root=new URL('../public/',import.meta.url)
const files=await readdir(root,{recursive:true,withFileTypes:true})
const privatePath=/[a-z]:[\\/]users[\\/]|\/home\/[^/\s]{1,60}\/|userImage[\\/]|xsec_token=|\.blend(?:\0|\r|\n|$)/i
let checked=0
for(const file of files){
 if(!file.isFile())continue
 const path=join(file.parentPath,file.name),name=relative(fileURLToPath(root),path)
 let data=await readFile(path)
 if(data[0]===31&&data[1]===139)data=gunzipSync(data)
 assert.ok(!privatePath.test(data.toString('latin1')),'Unpublishable reference in '+name)
 if(/\.(png|jpe?g|webp)$/i.test(name)){
  const m=await sharp(data).metadata()
  assert.ok(!m.exif&&!m.xmp&&!m.iptc&&!m.comments?.length,'Embedded text metadata in '+name)
 }
 checked++
}
console.log('Checked '+checked+' runtime files for private paths and image tags.')
