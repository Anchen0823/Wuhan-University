import * as T from 'three'
import {prng} from '../leaves.js'
import {track} from './stride.js'

const turn=Math.PI*2
const jerseys=[0x4b7887,0x2e3b51,0x934a36,0xe8e8df,0x226158,0xbb7532,0x394852,0xe8bf63,0x536e96]
const coats=[0x202633,0x46637b,0x343a36,0x80513e,0x3b424a,0x393a43,0x393735,0xe5dece,0xc9beb1,0x5e3741,0x384233]
const hats=[0x47473e,0xa06646,0x282d37,0xeee8da,0x444451,0x575662,0x512420]
const trims=[0xd6d7d6,0x252a38,0xb6c3ab,0x9d332b,0x352829,0xe9c561]
const shoes=[0x494d5b,0xe3e4df,0xdddcd4,0x282d35,0xd5d4bd,0x896f5e,0x484543]
const bottoms=[0x293044,0x434654,0x26282e,0x464445,0x363b41,0x474f5c,0x3d4a58]

export function session(winter){
 const r=prng(winter?356883:62777),actors=[]
 const choose=a=>a[Math.floor(r(0,a.length))]
 function student(x,z,yaw,kind='talk',options={}){
  const size=r(.945,1.093),tone=choose([0xcc9875,0xd9a385,0xd8ac8e,0xd7a587,0xe2b79a,0xc68e6a])
  const top=options.shirt||choose(winter?coats:jerseys)
  const kit=[top,choose(trims),choose(bottoms),tone,choose([0x201d21,0x271e1a,0x292626,0x362e28]),
   0xc2c0b9,0x2e2f36,0xe6e3da,choose(shoes),choose(winter?hats:trims),0x92594b,0x302626].map(x=>new T.Color(x))
  const actor={x,z,yaw,kind,size,phase:r(0,2.33),period:r(1.8,3.4),style:Math.floor(r(0,3)),
   step:r(-.139,.139),matrix:new T.Matrix4(),kit,...options}
  if(kind==='ball')actor.period=r(.709,.836)
  actors.push(actor)
 }
 if(!winter){
  for(let i=0;i<8;i++){
   const radius=36.5+(i+.5)*1.22
   const speed=[3.12,2.64,3.39,2.85,3.07,2.74,2.53,3.31][i]
   const count=i<4?4:2
   const origin=[40.2,34.1,61,20.8,155,181,8.6,17.81][i]
   for(let k=0;k<count;k++)student(0,0,0,'run',{
    radius,speed,period:r(.645,.76),distance:origin+k*(168.78+turn*radius)/count,
    shirt:!k&&!i?0xcb602a:undefined
   })
  }
  for(const side of [-1,1]){
   for(const s of [-1,1]){
    const x=-.6*(side<0?1:0)+s*6.53,z=side*64.85
    student(x,z-s*2.28,-s*1.46,'ball',{shirt:0xe0e4dc})
    student(x+1.86*s,z-s*2.04,s*1.62,'defend',{shirt:0x344f6e})
    student(x+2.38*s,z+2.96*s,s*1.27,'talk',{shirt:0x354d65})
    student(x-.75*s,z+2.83*s,-s*.78,'talk',{shirt:0xebd595,chat:true})
   }
  }
  for(const pair of [[-21,-19],[-11,15],[16,24],[-14,-33],[8,-28],[23,-8],[1,2]]){
   const [x,z]=pair
   for(const s of [-1,1])student(x+s*2.55,z,-s*1.57+Math.PI,'talk',{shirt:s===1?0x197867:0xe9dfce,chat:s===1})
  }
 }else{
  // Informal small groups on the snowy lawn. Preserve both basketball
  // aprons, the running lanes and the centre of the south approach.
  for(let i=0;i<22;i++){
   const x=(i%5-2)*11+r(-2.36,2.36)
   const z=(Math.floor(i/5)-2)*21+r(-3.4,3.4)
   const n=2+i%3
   for(let j=0;j<n;j++){
    const a=j*turn/n+i*2.31
    student(x+1.43*Math.sin(a),z+1.43*Math.cos(a),a,'snow',{lean:i%4===1&&j===0?.9:r(.06,.31),chat:j%2===1})
   }
  }
  for(const s of [-1,1]){
   for(const [u,v] of [[9,62],[6,64],[4,62],[19,57],[25,63],[12,72]]){
    student(s*u,-v,s*1.21,'snow',{lean:r(.21,.65),chat:u===9})
   }
  }
 }
 return actors
}

const scale=new T.Vector3()
export function locate(actor,t,centre,avoid){
 let {x,z,yaw,size}=actor
 if(actor.kind==='run'){
  const p=track(actor.radius,actor.distance+actor.speed*t)
  x=p.x;z=p.z;yaw=p.yaw
 }else if(actor.kind==='defend'){
  z+=.178*Math.sin(t*2+actor.phase)
 }
 const dx=centre.x+x-avoid.x,dz=centre.z+z-avoid.z
 const d=Math.hypot(dx,dz)
 if(Math.abs(avoid.y-centre.y)<2.45&&d<2.36){
  // Choose the passing side only on approach. Keep it if the player
  // crosses the line of travel instead of snapping through the camera.
  const gap=T.MathUtils.smootherstep(2.36-d,0,1.91)
  const side=dx*Math.cos(yaw)-dz*Math.sin(yaw)
  if(!actor.pass)actor.pass=side>=0?1:-1
  const distance=actor.pass*gap*Math.min(.814,Math.max(0,.748-side*actor.pass))
  x+=Math.cos(yaw)*distance
  z-=Math.sin(yaw)*distance
 }else actor.pass=0
 actor.matrix.makeRotationY(yaw).scale(scale.setScalar(size))
 actor.matrix.setPosition(centre.x+x,centre.y,centre.z+z)
}
