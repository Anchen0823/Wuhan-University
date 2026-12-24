// Keep the project in one editable Blender file. Split the exported scene
// before quantisation, so small features retain their own local precision.
import {NodeIO, Document, Logger} from '@gltf-transform/core'
import {ALL_EXTENSIONS, EXTTextureWebP} from '@gltf-transform/extensions'
import {copyToDocument, meshopt} from '@gltf-transform/functions'
import {MeshoptEncoder} from 'meshoptimizer'
import sharp from 'sharp'
import {bakeGround} from './ground-light.mjs'
import {mkdir, stat} from 'node:fs/promises'
import {fileURLToPath} from 'node:url'

const root=fileURLToPath(new URL('../',import.meta.url))
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS)
 .registerDependencies({'meshopt.encoder':MeshoptEncoder})
await MeshoptEncoder.ready
const source=await io.read(root+'output/campus.glb')
const input=source.getRoot()
const scene=input.getDefaultScene()||input.listScenes()[0]
if(scene.listChildren().length!==input.listNodes().length)throw Error('Expected Blender flat export')

// Sign outlines have short names, so use the position of the type instead.
function zone(node){
 const name=node.getName()
 if(name.startsWith('Grove_'))return ['campus','campus','hill','modern','lake','lake','canopy','canopy'][Number(name[6])]
 if(node.getMesh().listPrimitives()[0].getMaterial()?.getName().startsWith('Lettering_')){
  const [x,,south]=node.getTranslation()
  if(south>800)return x< -700?'west':x> -526&&south>1125?'track':x< -490?'street':'track'
  if(south>420)return 'gate'
  if(x< -525)return 'modern'
  return south< -185?'hill':'axis'
 }
 if(/^(国软|西区步道|西区街景)/.test(name))return 'west'
 if(/^(星湖路)/.test(name))return 'street'
 if(/^(星湖|竹园坡亭)/.test(name))return 'lake'
 if(/^(竹园操场|竹园东侧|信息学部图书馆|测绘遥感)/.test(name))return 'track'
 if(/^(计算机学院|卓尔体育馆|雷军科技楼|振华楼|桂园)/.test(name))return 'modern'
 if(/^(樱顶|樱园|老文学院|老外文楼)/.test(name))return 'hill'
 if(/^正门牌坊/.test(name))return 'gate'
 if(/^(行政楼|老理学院|宋卿体育馆|九一二操场|万林|点景)/.test(name))return 'axis'
 if(/^信息学部/.test(name))return 'info'
 if(/^(工学部|医学部|文理学部)/.test(name)&&name.endsWith('/ Glass'))return 'windows'
 return 'campus'
}
const packs=new Map()
for(const node of scene.listChildren()){
 const key=zone(node)
 if(!key)throw Error('Unknown node '+node.getName())
 if(!packs.has(key))packs.set(key,[])
 packs.get(key).push(node)
}
await mkdir(root+'public/zones',{recursive:true})
let sum=0
for(const [key,nodes] of packs){
 const doc=new Document().setLogger(new Logger(Logger.Verbosity.WARN))
 const s=doc.createScene(key)
 doc.getRoot().setDefaultScene(s)
 doc.getRoot().getAsset().copyright=input.getAsset().copyright
 const map=copyToDocument(doc,source,nodes)
 for(const node of nodes)s.addChild(map.get(node))
 for(const tex of doc.getRoot().listTextures()){
  if(tex.getMimeType()!=='image/jpeg')continue
  // Keep the full terrain texture dimensions. Other colours come from vertices.
  const bytes=await sharp(tex.getImage()).webp({quality:84,effort:5}).toBuffer()
  tex.setImage(bytes).setMimeType('image/webp')
  doc.createExtension(EXTTextureWebP).setRequired(true)
 }
 const uv=key==='west'?{quantizeTexcoord:16}:{}
 await doc.transform(meshopt({encoder:MeshoptEncoder,level:'high',quantizePosition:16,...uv,quantizationVolume:'mesh'}))
 const out=root+'public/'+(key==='campus'?'':'zones/')+key+'.glb'
 await io.write(out,doc)
 const {size}=await stat(out)
 console.log(key,nodes.length,size)
 sum+=size
}
await bakeGround(scene,root)
console.log('Packed',input.listNodes().length,'nodes in',packs.size,'files,',sum,'bytes')
