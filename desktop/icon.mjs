import sharp from 'sharp'
import {readFile,writeFile,mkdir} from 'node:fs/promises'

// Render the campus vector mark directly into PNG-backed Windows icon sizes.
const dir=new URL('../output/desktop/',import.meta.url)
await mkdir(dir,{recursive:true})
const mark=await readFile(new URL('../public/mark.svg',import.meta.url),'utf8')
const svg=Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128" width="512" height="512"><rect width="128" height="128" rx="28" fill="#16443b"/><g transform="translate(14 17)">'+mark+'</g></svg>')
const sizes=[16,24,32,48,64,128,256]
const head=Buffer.alloc(6+sizes.length*16),images=[]
head.writeUInt16LE(1,2)
head.writeUInt16LE(sizes.length,4)
let offset=head.length
for(const [i,n] of sizes.entries()){
 const data=await sharp(svg).resize(n,n).png().toBuffer()
 const p=6+16*i
 head[p]=head[p+1]=n%256
 head.writeUInt16LE(1,p+4)
 head.writeUInt16LE(32,p+6)
 head.writeUInt32LE(data.length,p+8)
 head.writeUInt32LE(offset,p+12)
 images.push(data)
 offset+=data.length
}
await writeFile(new URL('icon.ico',dir),Buffer.concat([head,...images]))
