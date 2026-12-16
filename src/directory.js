import {places} from './places.js'
import catalog from './catalog.json'

// The composed views stay in their curated order. Map entries use stable
// OSM IDs, so searching and sharing a building doesn't change the tour order.
export const tourSize=places.length
export const districts=['文理学部','工学部','信息学部','医学部']
const aliases={
 hill:'樱顶 狮子山 樱花城堡 yingding',library:'老图 老图书馆 旧图书馆 老图书馆楼 laotu old library',
 gate:'牌坊 大门 校门 正门 国立武汉大学 山门 gate paifang',
 sakura:'樱园 老斋舍 樱花 樱花大道 老宿舍 yinghua cherry sakura',
 hall:'行政楼 原工学院 xingzhenglou administration',
 field:'九一二 912 912操场 912运动场',science:'老理 老理学院 旧理学院 science',
 gym:'宋卿 宋卿体育馆 songqing',museum:'万林 万林艺术博物馆 美术馆 wanlin museum',
 luojia:'珞珈山 东湖 luojia',arts:'文理 本部 校本部',eng:'工学部 工部 工学部校区',
 it:'信息学部 信部 测绘校区 信息校区',med:'医学部 医部 医学部校区',
 cs:'计院 计算机 计算机学院大楼 计科 桂园广场 jisuanji jiyuan computer science cs',
 zall:'卓尔 体育馆 桂园广场 zall zhuoer',lei:'雷军楼 雷军科技楼 数院 数学与统计学院 leijun',
 zhenhua:'振华 振华楼 zhenhua',zhuyuan:'竹操 竹园操场 信息学部操场 竹园体育场 竹园运动场 球场 田径场 zhuyuan',
 'it-library':'信图 信部图书馆 信息学部图书馆 信息图书馆 xintu library',
 all:'武汉大学 武大 全景 全校鸟瞰 总览 全校 whu overview',
 r19725659:'总图 文理图书馆 新图 中心图书馆 图书馆总馆 library',
 w104218567:'15舍 16舍',w173419312:'一食堂 二食堂 清真食堂',w380915237:'三食堂 四食堂',
 c4:'国软 国软C4 C4 20舍 20号宿舍 信息学部20舍 国软宿舍 国际软件学院 guoruan',
 'west-lab':'星湖实验楼 星湖综合实验大楼 国软实验楼 综合楼',
 liesmars:'测绘遥感信息工程全国重点实验室 测绘遥感信息工程国家重点实验室 测绘国重 遥感国重 liesmars',
 'west-road':'国软到星湖 国软往星湖 西区坡道 上下坡 星湖三路 竹园操场方向',
 xinghu:'星湖 九曲桥 曲桥 星湖九曲桥 星湖公园 xinghu',
 grove:'竹园 竹林 竹林小径 坡亭 碧华轩',
 stonegarden:'星湖石径 石桌凳 汀步 小花园 石板路',
 'lake-road':'星湖路 信息学部商业街 步行街 快递 快递站 停车带 树荫路',
 coffee:'咖啡店 咖啡 瑞幸 瑞幸咖啡 luckin coffee 信息学部CBD'
}
const shortArea=['本部 文理','工部 工学','信部 信息','医部 医学']
const sizeOf=(b)=>Math.max(b.maxX-b.minX,b.maxY-b.minY)
function building([id,title,area,grade,height,ring]){
 const xs=ring.map(v=>v[0]),ys=ring.map(v=>v[1])
 const bounds={minX:Math.min(...xs),maxX:Math.max(...xs),minY:Math.min(...ys),maxY:Math.max(...ys)}
 const x=(bounds.minX+bounds.maxX)/2,y=(bounds.minY+bounds.maxY)/2,z=grade+height*.51
 const d=Math.max(80,sizeOf(bounds)*1.58+height*.98)
 return {id,title,short:title,area:districts[area],bounds,ring,floor:grade,roof:grade+height,
         eye:[x+.31*d,y-.63*d,z+.79*d],look:[x,y,z],fov:38,
         desc:'地图标注建筑，轮廓以金色标出。楼高和外观为估算。'}
}
export const buildings=catalog.map(building)
export const locations=places.concat(buildings)
export const indexOf=id=>locations.findIndex(p=>p.id===id)
export const specialViews=[
 {id:'c4',mode:'detail',name:'20 舍 · 院门外的坡道',words:'院门外的坡道 楼间坡道'},
 {id:'west-lab',mode:'detail',name:'国软 · 楼南停车场',words:'楼南停车场 共享电动车'},
 {id:'west-road',mode:'detail',name:'星湖三路 · 台阶',words:'台阶 西区台阶 星湖三路台阶'},
 {id:'zhuyuan',mode:'detail',name:'竹园操场 · 主席台',words:'白篷 主席台 白棚 看台'},
 {id:'lei',mode:'detail',name:'雷军科技楼 · 书形雕塑',words:'书形雕塑 书本雕塑 书型雕塑'},
 {id:'xinghu',mode:'detail',name:'星湖 · 博望亭',words:'博望亭 临水亭 湖心亭 六角亭'},
 {id:'grove',mode:'detail',name:'竹园 · 林间石阶',words:'林间石阶 坡上小亭'},
 {id:'stonegarden',mode:'detail',name:'星湖石径 · 林下石桌',words:'林下石桌 石桌 石凳'},
 {id:'lake-road',mode:'detail',name:'星湖路 · 林荫步道',words:'林荫步道 林荫道'},
 {id:'coffee',mode:'detail',name:'咖啡店 · 店外平台',words:'店外平台 咖啡平台 圆角坐凳'}
]
const digit='零一二三四五六七八九'
function normalize(s){
 return s.normalize('NFKC').toLowerCase()
  .replace(/九一二/g,'912').replace(/([一二三四五六七八九]?)十([一二三四五六七八九]?)/g,
   (_,a,b)=>String((a?digit.indexOf(a):1)*10+(b?digit.indexOf(b):0)))
  .replace(/[一二三四五六七八九]/g,c=>String(digit.indexOf(c)))
  .replace(/(\d+)号?教学楼/g,'$1教').replace(/(\d+)号?(?:宿)?舍/g,'$1舍')
  .replace(/[\s·•\-—()]/g,'')
}
function entry(i,name,words,mode=''){
 const p=locations[i],district=districts.indexOf(p.area)
 const terms=[name,p.short,words,aliases[p.id]||'',p.area,shortArea[district]||'']
 if(p.id==='eng'||p.id==='arts'||p.id==='it'||p.id==='med')terms.push(p.title)
 const keys=terms.flatMap(s=>s.split(' ')).map(normalize).filter(Boolean)
 return {i,name,mode,keys,title:normalize(name)}
}
const rows=locations.map((p,i)=>entry(i,p.title,''))
for(const {id,mode,name,words} of specialViews)rows.push(entry(indexOf(id),name,words,mode))
function matches(key,term){
 if(!key.includes(term))return false
 const number=term.match(/\d+/)?.[0]
 return !number||key.match(/\d+/g)?.includes(number)
}
export function findPlaces(query='',scope='tour'){
 const input=query.trim().split(/\s+/).map(normalize).filter(Boolean)
 const terms=input.flatMap(s=>s.split(/^(信部|医部|工部|本部|信息学部|文理学部|医学部|工学部)(?=.)/).filter(Boolean))
 const exact=input.join('')
 const result=[]
 for(const r of rows){
  const p=locations[r.i]
  if(!input.length&&r.mode)continue
  if(scope==='tour'&&!input.length&&r.i>=tourSize)continue
  if(scope!=='tour'&&scope!=='all'&&p.area!==scope&&p.title!==scope)continue
  let score=r.i<tourSize?3:0
  if(input.length){
   // A number denotes the whole dormitory or classroom number (7 ≠ 17).
   if(!terms.every(t=>r.keys.some(k=>matches(k,t))))continue
   if(r.title===exact)score+=60
   if(p.id==='c4'&&/^(信部|信息学部)?20舍$/.test(exact))score+=70
   for(const t of terms)score+=r.keys.includes(t)?25:r.title.startsWith(t)?14:r.title.includes(t)?8:0
   if(r.mode&&!terms.some(t=>specialViews.some(v=>v.id===p.id&&v.words.includes(t))))continue
  }
  result.push({...r,score})
 }
 return result.sort((a,b)=>b.score-a.score||a.i-b.i)
}

// A scene mesh can contain many buildings. Pick the actual footprint instead
// of assigning a whole rendering batch to whichever name it carries.
const groups=[
 ['国软 C4','c4'],['国软 · 星湖综合实验大楼','west-lab'],['国软 · 楼南停车场','west-lab'],
 ['西区步道','west-road'],
 ['测绘遥感实验室','liesmars'],
 ['星湖路咖啡店','coffee'],['星湖石径','stonegarden'],['竹园坡亭','grove'],
 ['星湖路','lake-road'],['星湖','xinghu'],
 ['樱顶','library'],['樱园','sakura'],['正门牌坊','gate'],['九一二操场','field'],
 ['万林','museum'],['宋卿体育馆','gym'],['老理学院','science'],['行政楼','hall'],
 ['计算机学院','cs'],['振华楼','zhenhua'],['雷军科技楼','lei'],['卓尔体育馆','zall'],
 ['竹园操场','zhuyuan'],['信息学部图书馆','it-library']
]
export function atPoint(x,y,pad=.48){
 let nearest=-1,min=pad*pad
 for(let k=0;k<buildings.length;k++){
  const {bounds:b,ring}=buildings[k]
  if(x<b.minX-pad||x>b.maxX+pad||y<b.minY-pad||y>b.maxY+pad)continue
  let inside=false
  for(let i=0,j=ring.length-1;i<ring.length;j=i++){
   const [a,c]=ring[j],[r,t]=ring[i],dx=r-a,dy=t-c
   if((c>y)!==(t>y)&&x<(y-c)*dx/dy+a)inside=!inside
   const u=Math.max(0,Math.min(1,((x-a)*dx+(y-c)*dy)/(dx*dx+dy*dy||1)))
   const d=(x-a-u*dx)**2+(y-c-u*dy)**2
   if(d<min){min=d;nearest=k+tourSize}
  }
  if(inside)return k+tourSize
 }
 return nearest
}
export function placeAt(hit){
 if(!hit)return -1
 const {object,point}=hit,name=object.name
 if(name.startsWith('星湖路')&&(name.includes('6舍')||name.includes('2舍')))return atPoint(point.x,-point.z,1)
 if(name.includes('流芳廊'))return indexOf('w1495928504')
 const found=groups.find(([prefix])=>name.startsWith(prefix))
 if(found)return indexOf(found[1])
 if(name==='Relief'||object.material.name==='Lake')return -1
 return atPoint(point.x,-point.z)
}
