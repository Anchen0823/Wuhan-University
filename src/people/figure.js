// Adult figures, metres. Mesh coordinates are local to a joint. The same
// geometry can be driven by every athlete in a distance tier and season.
import * as T from 'three'

export const bones=15
export const colours=12
export const stride=bones*3+colours

const shirt=0,trim=1,pants=2,skin=3,hair=4,sole=5,lining=6,white=7,shoe=8,
 cap=9,lip=10,brow=11
const pi=Math.PI,sin=Math.sin,cos=Math.cos
export function figure(winter=false,close=true,style=0){
 const positions=[],palette=[],index=[],tint=[]
 const N=close?14:7
 let bone=0
 // Sections are [altitude, lateral extent, depth, forward offset, side
 // offset, value]. The front of the body points in the -Z direction.
 // Each elbow and knee uses a single, unbroken tube. Only rings near
 // the joint need a second transform and a blend weight on the GPU.
 function point(x,y,z,c,value=1,joint=0){
  const blend=joint?T.MathUtils.smootherstep(-y-joint,-.084,.084):0
  if(blend===1){
   positions.push(x,y+joint,z)
   palette.push(bone+1,c,0,0)
  }else{
   positions.push(x,y,z)
   palette.push(bone,c,joint,blend)
  }
  tint.push(value,value,value)
 }
 function loft(c,sections,n=N,options={}){
  const base=positions.length/3
  const {flute=0,sculpt,joint=0}=options
  for(const [j,[y,w,h,z=0,x=0,light=1]] of sections.entries()){
   for(let i=0;i<n;i++){
    const a=2*pi*i/n
    const crinkle=(sin(6*a+y*7.2)+.44*sin(a*11.8+y*2.3))*flute
    const p=[x+(w+crinkle)*sin(a),y,z-(h+crinkle)*cos(a)]
    if(sculpt)sculpt(p,a,j)
    point(...p,c,light*(1+.031*Math.sin(3*a+y*8)+crinkle*9),joint)
    if(j){
     const k=base+(j-1)*n+i,q=base+(j-1)*n+(i+1)%n
     index.push(k,k+n,q,q,k+n,q+n)
    }
   }
  }
  const end=base+(sections.length-1)*n
  for(let i=1;i<n-1;i++)index.push(base,base+i,base+i+1,end,end+i+1,end+i)
 }
 function oval(c,x,y,z,w,height,h,n=close?10:6,count=close?6:4){
  const rings=[]
  for(let i=0;i<=count;i++){
   const a=pi*(i/count-.5),s=Math.max(.012,cos(a))
   rings.push([y+height*sin(a),w*s,h*s,z,x,.925+.077*sin(a)])
  }
  loft(c,rings,n)
 }
 function piping(c,x,y,z,w,height,h){
  loft(c,[[y-height/2,w,h,z,x],[y+height/2,w,h,z,x]],close?14:7)
 }
 function cord(c,a,b,r){
  const p=new T.Vector3(...a),q=new T.Vector3(...b)
  const z=q.clone().sub(p).normalize(),x=new T.Vector3(0,0,1)
  if(Math.abs(z.z)>.94)x.set(0,1,0)
  x.cross(z).normalize()
  const y=z.clone().cross(x)
  const base=positions.length/3
  for(const origin of [p,q])for(let i=0;i<5;i++){
   const axis=origin.clone().addScaledVector(x,r*cos(i*.4*pi)).addScaledVector(y,r*sin(i*.4*pi))
   point(...axis.toArray(),c)
  }
  for(let j=0;j<5;j++){
   const k=base+j,q=base+(j+1)%5
   index.push(k,q,k+5,k+5,q,q+5)
  }
 }
 // Waist, shoulders, neck. A winter coat has actual baffles and a hood.
 bone=2
 loft(pants,[[-.102,.136,.081,.01,0,.79],[-.056,.171,.114,.014],[.043,.16,.094,.006],[.087,.14,.08,.004]])
 bone=0
 loft(skin,[[.462,.074,.074],[.543,.06,.064,-.012],[.629,.052,.053,-.027]])
 if(winter){
  const layers=[[-.116,.207,.146,.004,0,.71]]
  for(let j=0;j<5;j++){
   const w=.21+.016*cos(j*1.43),z=.139+.012*cos(j*1.263)
   const y=-.11+j*.107
   layers.push([y,w-.006,z,.004,0,.747],[y+.028,w+.004,z+.012],[y+.078,w+.003,z+.011])
  }
  layers.push([.418,.222,.147,0,0,.84],[.463,.214,.132],[.51,.142,.107])
  loft(shirt,layers,N,{flute:.003})
  oval(shirt,0,.443,.09,.15,.109,.101)
  piping(trim,0,.502,-.014,.118,.118,.105)
  if(close){
   for(const s of [-1,1]){
    cord(lining,[s*.119,.008,-.131],[s*.171,.12,-.094],.007)
    for(let j=0;j<5;j++)cord(lining,[s*.004,-.116+j*.114,-.154],[s*.004,j*.114,-.153],.0045)
   }
   oval(white,0,.447,-.147,.008,.019,.006)
  }
 }else{
  loft(shirt,[[-.043,.193,.139,.003,0,.77],[-.027,.199,.143],[.039,.183,.134,.003],
    [.124,.169,.109,.009],[.185,.16,.117,.007,0,.91],[.303,.181,.127,-.006],[.365,.205,.129,-.009],
    [.431,.219,.113,.002],[.463,.19,.108,.006],[.495,.08,.075]],N,{flute:.0042})
  piping(trim,0,.49,0,.091,.082,.022)
  if(close){
   for(const s of [-1,1]){
    cord(trim,[s*.079,.494,-.008],[s*.19,.46,.007],.007)
    cord(trim,[s*.078,.49,.011],[s*.195,.456,.028],.004)
   }
   oval(trim,.092,.347,-.126,.016,.02,.004)
   cord(white,[.08,.348,-.13],[.102,.35,-.13],.002)
  }
 }
 // A simplified anonymous face. The ear, cheek, eye socket and nose
 // are separately shaped so an oblique silhouette reads at walking height.
 bone=1
 loft(skin,[[0,.029,.041,-.048,0,.73],[.016,.053,.076,-.023],[.049,.072,.093,-.004],
    [.084,.078,.098,0],[.111,.081,.099,.002],[.143,.077,.104,.004],
    [.18,.071,.086,.007],[.217,.034,.051,.007]],N,{sculpt:(p,a,j)=>{
   if(j===4&&cos(a)>.63)p[2]+=.004
  }})
 for(const s of [-1,1]){
  oval(skin,s*.079,.092,.009,.012,.027,.016,7,4)
  if(!close)continue
  oval(brow,s*.033,.108,-.088,.012,.0032,.003,7,4)
  cord(hair,[s*.018,.124,-.097],[s*.045,.124,-.084],.0023)
  oval(skin,s*.033,.102,-.088,.014,.0029,.002,7,4)
 }
 if(close){
  loft(skin,[[.066,.008,.007,-.096],[.073,.014,.012,-.104],[.088,.008,.011,-.101],[.121,.005,.004,-.093]],8)
  oval(lip,0,.043,-.099,.018,.0024,.0027)
 }
 loft(hair,[[-.006,.057,.049,.05],[.054,.078,.064,.049],[.154,.089,.117,.01],
  [.19,.086,.098,.006],[.222,.06,.082,.011],[.236,.018,.024,.012]],N,{sculpt:(p,a,j)=>{
   if(j<2&&cos(a)>.01)p[1]+=(j?.084:.156)*Math.max(0,cos(a))
   if(j===2&&cos(a)>.28)p[1]+=.013*sin(a*7)
  }})
 if(style%2===1){
  oval(hair,0,.119,.111,.039,.043,.042)
  loft(hair,[[-.105,.022,.033,.188,.021],[.016,.043,.033,.144,-.003],[.126,.034,.031,.11,.001]],9)
 }
 if(winter||style===2){
  loft(cap,[[.118,.092,.115,.011,0,.75],[.17,.095,.119,.007],
    [.206,.087,.108,.009],[.237,.06,.076,.013],[.251,.019,.025,.01]],N)
  if(winter){
   piping(cap,0,.138,.007,.097,.123,.042)
   if(style===1)oval(cap,0,.257,.014,.028,.027,.026)
  }else oval(cap,0,.137,-.099,.08,.009,.081)
 }
 for(const s of [-1,1]){
  const j=s<0?3:9
  // The femur and tibia point along local -Y. The rig compensates length.
  bone=j
  if(!winter){
   loft(skin,[[-.821,.036,.042],[-.723,.042,.048,.008],[-.641,.052,.061,.012],
    [-.584,.058,.069,.018],[-.53,.056,.065,.019],[-.482,.047,.055,.007],
    [-.442,.051,.056,-.002],[-.417,.054,.058,-.002],[-.372,.058,.061],[-.18,.081,.082]],N,{joint:.437})
   loft(pants,[[-.337,.095,.097,0,0,.78],[-.318,.097,.1],[-.214,.09,.097],[-.129,.096,.108,.01],
    [-.039,.1,.103],[.017,.091,.096]],N,{flute:.0026})
   if(close){
    piping(trim,0,-.328,.001,.099,.103,.009)
    cord(trim,[s*.099,-.327,.015],[s*.096,-.066,-.01],.0031)
   }
  }else loft(pants,[[-.861,.049,.054],[-.784,.051,.057],[-.692,.059,.071,.008],
    [-.595,.069,.077,.013],[-.514,.068,.076,.007],[-.44,.066,.075],
    [-.411,.071,.075],[-.282,.083,.084],[-.11,.096,.11],[.02,.087,.097]],N,{flute:.0027,joint:.437})
  bone=j+1
  if(!winter){
   loft(white,[[-.431,.044,.046],[-.39,.044,.046],[-.38,.049,.051],[-.274,.054,.061,.006]])
   if(close)piping(trim,0,-.291,.006,.055,.062,.009)
  }
  bone=j+2
  // The sole keeps the heel and the ball of the foot in both tiers.
  const profile=(p,a)=>{p[0]*=1-.105*cos(a);p[1]+=Math.max(0,cos(a)-.901)*.106}
  loft(sole,[[-.09,.051,.126,-.047,0,.55],[-.082,.059,.139,-.047],
   [-.063,.061,.14,-.047],[-.055,.055,.131,-.046]],14,{sculpt:profile})
  loft(shoe,[[-.063,.056,.137,-.045],[-.042,.058,.136,-.044],
   [-.026,.053,.118,-.024],[.017,.048,.079,.005],[.024,.046,.061,0]],N)
  if(close){
   for(const side of [-1,1]){
    cord(trim,[side*.048,-.034,-.093],[side*.053,-.002,-.012],.006)
    cord(trim,[side*.051,-.046,-.079],[side*.056,-.026,.027],.005)
   }
   for(let u=0;u<4;u++)cord(white,[-.027,-.001-u*.007,-.052-u*.021],[.027,-.001-u*.007,-.053-u*.021],.003)
  }
  bone=j+3
  if(winter){
   loft(shirt,[[-.559,.043,.045],[-.528,.054,.054],[-.444,.065,.065],[-.37,.071,.073],
    [-.298,.067,.073,.007],[-.241,.071,.077],[-.122,.078,.086],[-.032,.078,.084],
    [.031,.057,.062],[.047,.025,.043]],N,{joint:.301,flute:.0024})
  }else{
   loft(skin,[[-.574,.028,.034],[-.468,.033,.038],[-.397,.042,.052],
    [-.334,.043,.046],[-.3,.042,.045,.003],[-.272,.046,.051],[-.207,.054,.056],
    [-.094,.058,.064],[0,.054,.058]],N,{joint:.301})
   loft(shirt,[[-.176,.067,.071,0,0,.829],[-.122,.073,.079],[-.032,.076,.081],
    [.031,.057,.062],[.047,.025,.043]],N,{flute:.0024})
   if(close)piping(trim,0,-.168,0,.071,.075,.009)
  }
  bone=j+4
  if(winter)piping(lining,0,-.237,0,.051,.05,.031)
  if(close&&s<0){
   piping(lining,0,-.226,0,.043,.045,.027)
   oval(brow,-.042,-.224,0,.008,.017,.016)
  }
  bone=j+5
  const glove=winter?lining:skin
  oval(glove,0,-.041,0,.033,.064,.046)
  oval(glove,-s*.025,-.036,-.031,.019,.039,.018,7,4)
  if(close)for(let t=0;t<4;t++)oval(glove,-s*.009,-.077,-.026+.017*t,.027,.029,.011,6,3)
 }
 const g=new T.BufferGeometry()
 for(const [key,list,n] of [['position',positions,3],['color',tint,3],['tag',palette,4]])
  g.setAttribute(key,new T.Float32BufferAttribute(list,n))
 g.setIndex(index)
 g.computeVertexNormals()
 return g
}
