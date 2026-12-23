// Cameras use the same east, north, up frames as the Blender model.
import views from '../model/views.json'
import frames from './frames.json' with {type:'json'}
const cherry = [-176,280.6,40,.217], axis=[89,-33,32,Math.PI+.115]
const point = (frame,p) => {
 if(!frame) return p
 const [x,y,z,t]=frame, c=Math.cos(t), s=Math.sin(t)
 return [x+c*p[0]-s*p[1],y+s*p[0]+c*p[1],z+p[2]]
}
export const places=[
 ['hill','樱顶','樱顶 · 老图书馆','文理学部','沿老斋舍的石阶登上狮子山，青瓦飞檐间是老图书馆。',cherry,[79,-225,104],[0,-52,0],37],
 ['gate','校门牌坊','国立武汉大学牌坊','文理学部','穿过六字牌坊，沿自强大道走进珞珈山。',[-700.815,-477.46,12,-.879],[3,-24,3.5],[0,0,3.8],32],
 ['library','老图书馆','老图书馆','文理学部','三重屋檐层层收起，宝顶立在樱园中轴线上。',cherry,[33,-88,32],[0,-5,11],31],
 ['sakura','樱花大道','樱花大道与老斋舍','文理学部','樱花大道依山而行，三道拱门后的石阶通往樱顶。',cherry,[3,-131,6],[0,-85,-5],41],
 ['hall','行政楼','行政楼','文理学部','原工学院正对九一二操场，重檐方顶与双塔相映。',axis,[-83,-151,65],[0,-17,12],36],
 ['field','九一二操场','九一二操场','文理学部','从老理学院向南望，跑道尽头是层层石阶和行政楼。',axis,[114,-359,180],[0,-128,-3],42],
 ['science','老理学院','老理学院','文理学部','九一二操场北端，圆穹顶与行政楼的方形屋顶遥相呼应。',[54,265,29,.115],[41,-149,55],[0,-2,8],36],
 ['gym','宋卿体育馆','宋卿体育馆','文理学部','狮子山西南麓，青瓦屋檐下是一排高窗。',[-365,64,31,Math.PI/2+.13],[58,-96,43],[0,0,7],36],
 ['museum','万林','万林艺术博物馆','文理学部','悬挑的展厅向北伸出，俯瞰山脚草坪。',null,[-336,-3,98],[-231,-114,33],36],
 ['luojia','珞珈山','珞珈山与东湖','文理学部','从东湖上空回望，山林沿湖岸起伏，校园在山脚展开。',null,[123,-1111,632],[490,-130,32],43],
 ['arts','文理学部','文理学部','珞珈山校区','从正门到樱顶，自强大道串起山林间的教学楼和运动场。',null,[-1060,-1390,1120],[-78,-47,22],45],
 ['eng','工学部','工学部','珞珈山校区','弘毅大道横贯工学部，向北便是东湖。',null,[-112,12,547],[-243,563,14],45],
 ['it','信息学部','信息学部','珞珈山校区','八一路以南，教学楼与学生宿舍分布在操场四周。',null,[-863,-1734,582],[-553,-1058,15],47],
 ['med','医学部','医学部','珞珈山校区','越过东湖西侧的水湾，来到医学部。',null,[-1330,1150,505],[-1040,1835,12],42],
 ['all','全校鸟瞰','武汉大学','珞珈山校区','湖光山色间，四个学部沿东湖之滨展开。',null,[-205,-1310,4750],[-205,283,0],47]
].map(([id,short,title,area,desc,f,a,b,fov])=>({id,short,title,area,desc,eye:point(f,a),look:point(f,b),fov}))

const surveyed=views.map(p=>{
 const f=frames[p.frame]
 const camera=([a,b,fov])=>({eye:point(f,a),look:point(f,b),fov})
 return {id:p.id,title:p.name,short:p.id==='xinghu'?'星湖与九曲桥':p.id==='coffee'?'咖啡店':p.name,area:p.area,desc:p.description,
         floor:f[2],...camera(p.overview),walk:camera(p.walk),
         feature:p.feature,detail:p.detail&&camera(p.detail)}
})
for(const [anchor,area] of [['gym','文理学部'],['it','信息学部']]){
 const position=places.findIndex(p=>p.id===anchor)+1
 places.splice(position,0,...surveyed.filter(p=>p.area===area))
}
