"""Preprocess terrain, vegetation, paving and the surrounding urban fabric."""
from pathlib import Path
import json,random,math,pickle
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.spatial import Delaunay
import shapely as sh
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from PIL import Image,ImageDraw,ImageFilter,ImageChops
import layout as L
import star_site as site
import west_site
from geom import *
R=Path(__file__).resolve().parents[1]
O=R/'output'
O.mkdir(exist_ok=True)
data=json.loads((R/'model'/'map.json').read_text('utf8'))
zones=[unary_union([Polygon(p) for p in a]) for a in data['zones'].values()]
zone=unary_union(zones).buffer(1)
lake=Polygon(data['lake']).buffer(0)
xmin,ymin,xmax,ymax=L.extent
dem=gaussian_filter(np.array(data['elevation']),1.45)
rng=random.Random(1893)
def clamp(x):return np.clip(x,0,1)
def local(x,y,f):
 a,b,z,t=f[:4]
 return (x-a)*cos(t)+(y-b)*sin(t),(y-b)*cos(t)-(x-a)*sin(t)
def world2(f,x,y):
 a,b,z,t=f[:4]
 return a+x*cos(t)-y*sin(t),b+x*sin(t)+y*cos(t)
def elevation(x,y):
 h=map_coordinates(dem,[(150.08-y/16.53),(82.79+x/16.47)],order=1,mode='nearest')-23
 h=np.maximum(3,h)
 h=10+(h-10)*np.where(h>10,.87,.82)
 # Soften the noisy surface model, then grade the historic courtyards.
 def level(f,l,r,b,t,w,z=None):
  nonlocal h
  u,v=local(x,y,f)
  a=clamp(1-np.maximum(np.maximum(l-u,u-r),np.maximum(b-v,v-t))/w)
  h=h*(1-a)+a*(f[2] if z is None else z)
 for f in L.fields:level(f,-58,58,-97,97,28)
 level(L.gym,-33,33,-23,24,22)
 level(L.museum,-32,32,-52,54,20)
 level((-244,-264,18,0),-65,68,-97,95,28)
 level(L.gate,-24,24,-47,100,45,11.86)
 # The south court of Zhenhua is below the gate plaza. Its finish must
 # override the broad falloff from the gate, which otherwise buries the steps.
 for f,l,r,b,t,w in L.terraces:level(f,l,r,b,t,w)
 h=west_site.terrain(x,y,h)
 a,b=local(x,y,L.admin)
 level(L.admin,-74,74,-246,27,29,22+9.97*clamp((b+47)/4))
 a,b=local(x,y,L.science)
 level(L.science,-70,70,-41,36,28,22+6.95*clamp((b+37)/13))
 a,b=local(x,y,L.cherry)
 level(L.cherry,-110,110,-111,31,33,23.97+15.78*clamp((b+56)/6))
 # Lower shore gently, with a sharp line at the water.
 return h
# Variable sampling density protects level changes at the base of the stairs.
def grid(x1,x2,y1,y2,d):
 a,b=np.meshgrid(np.arange(x1,x2+.01,d),np.arange(y1,y2+.01,d))
 return np.column_stack([a.ravel(),b.ravel()])
cloud=[grid(xmin,xmax,ymin,ymax,15),grid(-795,980,-750,825,7.5)]
# Match the break lines of the road grades, including the narrow stair flight.
west_x=np.unique(np.r_[np.arange(-1052,-635,3.),west_site.xs])
west_y=np.unique(np.r_[np.arange(-1214,-1031,3.),[v for v,_ in west_site.sections]])
cloud.append(np.stack(np.meshgrid(west_x,west_y),-1).reshape(-1,2))
cloud.append(grid(-495,-461,-1114,-1090,1))
cloud.append(grid(-1003,-899,-1100,-927,3))
for f,l,r,b,t,w in L.terraces:
 a,b=grid(l-6,r+6,b-6,t+6,5).T
 cloud.append(np.column_stack(world2(f,a,b)))
for f,reg in [(L.cherry,(-113,113,-113,34,2)),(L.admin,(-74,74,-51,-18,1.5)),(L.science,(-70,70,-43,-20,2)),(L.gate,(-31,31,-51,65,4))]:
 a,b=grid(*reg).T;cloud.append(np.column_stack(world2(f,a,b)))
edge=lake.boundary
pond=Polygon(site.shore)
# Dense contours keep the cut inside the masonry of the new revetment.
for offset in [-.65,-.16,.12,.65]:
 cloud.append(np.array(pond.buffer(offset,quad_segs=2).exterior.segmentize(1.6).coords))
cloud.extend([grid(-625,-600,-1183,-1156,1.0),grid(-605,-530,-1182,-1127,3.)])
for d in [-4,0,6,16]:
 for g in sh.get_parts(lake.buffer(d)):
  p=np.array(g.exterior.simplify(2.2).segmentize(9).coords)
  cloud.append(p[(p[:,0]<xmax)&(p[:,1]<ymax)&(p[:,0]>xmin)&(p[:,1]>ymin)])
xy=np.unique(np.concatenate(cloud).round(2),axis=0)
x,y=xy.T
z=elevation(x,y)
sh.prepare(lake)
dist=sh.distance(sh.points(xy),edge)
z=z*clamp(dist/52)+1.7*clamp(dist/5)*(1-clamp(dist/52))
z[sh.contains_xy(lake,x,y)]=-2
z[sh.contains_xy(pond.buffer(-.015),x,y)]=L.xinghu[2]+site.water-.58
z+=np.array([site.mound(a,b) if -626<a<-599 and -1183<b<-1156 else 0 for a,b in xy])
tri=Delaunay(xy)
def height(x,y):
 t=tri.find_simplex((x,y))
 if t<0:return 0
 p=tri.transform[t]
 a,b=p[:2]@([x,y]-p[2])
 return float(z[tri.simplices[t]]@[a,b,1-a-b])
np.savez(O/'relief.npz',v=np.column_stack([xy,z]).astype('f'),f=tri.simplices.astype('i'))
(R/'src'/'west-route.json').write_text(json.dumps(west_site.walk(height),separators=(',',':'))+'\n','utf8')
print('Terrain',len(x),flush=True)
# Orthophoto-free surface painting. One texel per metre, with 2x drafting.
W,H=xmax-xmin,ymax-ymin
def pixels(p,scale=2):return [(round((x-xmin)*scale),round((ymax-y)*scale)) for x,y in p]
def polyfill(draw,p,c,sc=2):draw.polygon(pixels(p,sc),fill=c)
ground=Image.new('RGB',(2*W,2*H),'#c7cbb3')
pen=ImageDraw.Draw(ground)
for g in sh.get_parts(zone.buffer(19)):polyfill(pen,g.exterior.coords,'#94a86b')
clear=[];woods=[]
for i,k,s,p in data['areas']:
 g=Polygon(p).buffer(0)
 if not zone.buffer(4).intersects(g) or g.area>950000:continue
 color={'grass':'a0b776','wood':'77965e','forest':'77965e','scrub':'849962','park':'92a966','garden':'9fac74','parking':'b6b7aa','pedestrian':'d5c7af','square':'d6c6ad','water':'75a7aa','swimming_pool':'63b6cc','sports_centre':'b5aa8b','pitch':('559397' if s=='tennis' else '72a35e' if s=='soccer' else 'ae7760'),'playground':'c28e6d'}.get(k)
 if color:polyfill(pen,p,'#'+color)
 if k in ['water','swimming_pool','parking','square','pedestrian','sports_centre','pitch','playground']:clear.append(g)
 if k in ['wood','forest']:woods.append(g)
 if k=='pitch' and s in ('basketball','tennis','volleyball','badminton'):
  pts=np.array(g.minimum_rotated_rectangle.exterior.coords[:4]);a,b,c,d=pts
  pen.line(pixels([a,b,c,d,a]),'#efebce',1)
  if np.linalg.norm(b-a)>np.linalg.norm(d-a):b,d=d,b
  pen.line(pixels([(a+d)/2,(b+c)/2]),'#efebce',1)
  for u,v in [(a,b),(d,c)]:
   u1=u*.66+v*.34;v1=u*.34+v*.66
   dt=(pts.mean(axis=0)-(u+v)/2)*.35
   pen.line(pixels([u1,u1+dt,v1+dt,v1]),'#eee4c7',1)
roads=[]
for i,k,n,p in data['roads']:
 w=L.size(k,n)
 if len(p)>1:roads.append((w,p,n,k));clear.append(LineString(p).buffer(w*.5+1.35,quad_segs=2))
for passno in range(2):
 for w,p,n,k in sorted(roads):
  color='#c9c1aa' if passno==0 else '#d4c4a8' if w<=3 else '#b7ada2' if w<6 else '#878888'
  if n=='樱花大道' and passno:color='#b49881'
  pen.line(pixels(p),color,round(w*2)+(0 if passno else 4),joint='curve')
for i,k,s,p in data['areas']:
 if k=='pedestrian' and Polygon(p).area<16000:polyfill(pen,p,'#d7c9b2')
for f,w,d in [(L.cherry,220,142),(L.gate,38,105),(L.gym,60,42),(L.admin,140,265),(L.science,137,66),(L.museum,59,104)]+[(a,112,191) for a in L.fields]:
 off=-37 if f==L.cherry else -110 if f==L.admin else 0
 pts=[world2(f,r*w/2,off+t*d/2) for r,t in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 clear.append(Polygon(pts))
 if f!=L.admin:polyfill(pen,pts,'#cfbfa3' if f!=L.cherry else '#c7b99c')
for f in L.wings:
 polyfill(pen,[world2(f,i*18,j*22) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],'#cbbba1')
for off in (-44,44):
 polyfill(pen,[world2(L.cherry,off+i*10,-9+j*26) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],'#97aa6d')
# Feather the off-campus context so the map can terminate quietly.
border=Image.new('L',(W,H))
for g in sh.get_parts(zone.buffer(15)):polyfill(ImageDraw.Draw(border),g.exterior.coords,255,1)
# Carry the context of the west-facing views out to the mapped city streets.
edge_mask=Image.new('L',(W,H))
ImageDraw.Draw(edge_mask).polygon(pixels([(-1225,310),(-772,310),(-748,-620),(-1150,-620)],1),fill=205)
ImageDraw.Draw(edge_mask).polygon(pixels([(-1160,-918),(-798,-927),(-774,-1316),(-1150,-1326)],1),fill=203)
border=ImageChops.lighter(border,edge_mask)
border=border.filter(ImageFilter.GaussianBlur(42))
ground=ground.resize((W,H),Image.Resampling.LANCZOS)
ground=Image.composite(ground,Image.new('RGB',(W,H),'#cfcfbc'),border)
pen=ImageDraw.Draw(ground)
shade=Image.new('L',(W,H))
ao=ImageDraw.Draw(shade)
skip={103753737,103753734,103753740,1383419887,1383419888,1389860246,103752732,-19232955,-19232956,*range(1389536025,1389536032),*range(1444076090,1444076100)}
camp=zone.buffer(3);sh.prepare(camp)
blocks=[]
for id,p,holes,t in data['buildings']:
 g=Polygon(p,holes).buffer(0)
 if g.is_empty:continue
 cx,cy=g.centroid.coords[0]
 clear.append(g.buffer(1.7,quad_segs=2))
 polyfill(ao,p,123,1)
 if id in skip or id in (1492683408,1492683409,1488493449,1493318325,1443347849):continue
 if t.get('building')=='grandstand' and -12<cx<153 and -20<cy<222:continue
 if abs(cx-54)<66 and abs(cy-265)<29:continue
 if t['building']=='roof' and g.area<110:continue
 for piece in sh.get_parts(g.simplify(.45)):
  if piece.area<12:continue
  a,b=piece.centroid.coords[0]
  region=next((j for j,l in enumerate(zones) if l.intersects(piece.centroid)),4)
  outline=list(piece.exterior.coords[:-1])
  levels=[height(*v) for v in outline]
  blocks.append((id,outline,[list(h.coords[:-1]) for h in piece.interiors],t,region,min(levels)-.4,float(np.mean(levels)),piece.area))
print('Buildings',len(blocks),flush=True)
with open(O/'blocks.dat','wb') as fh:pickle.dump(blocks,fh)


# Density and placement, respecting mapped streets, courtyards, sports fields.
trees=[]
def tree(x,y,h,typ=0):
 q=height(x,y)
 if q<.3:return
 variant=rng.randrange(8)
 if typ>=4:variant%=2
 if not planted and -641<x<-489 and -1208<y<-1093:return
 if not planted and any(l<(u:=local(x,y,f))[0]<r and b<u[1]<t for f,l,r,b,t in beds):return
 trees.append([round(x,2),round(y,2),round(q-.32,2),round(h,2),typ,variant])
 r=h*(.29 if typ==1 else .38)
 u,v=x-xmin,ymax-y
 ao.ellipse((u-r,v-r,u+r,v+r),fill=92)
# Replace random trees on the surveyed forecourts with planted rows.
beds=[(L.computing,-80,80,-34,10),(L.zall,-49,68,-61,131),
      (L.lei,-39,75,-67,70),(L.lei,66,148,-23,8),
      (L.zhenhua,-62,22,-63,23),(L.zhuyuan,-59,60,-101,109),
      (L.it_library,-51,51,-33,39),(L.courts,-11,48,-68,70),
      (L.dorm18,-36,36,-16,14),(L.c4,-37,104,-88,29),
      ((-950,-1016,0,0),-46,54,-83,82),((-844,-1090,0,0),-55,51,-9,8),
      ((-741,-1142,0,0),-13,11,-47,44)]
planted=False
# Cell jitter sampling gives an open understory between wooded masses.
r=np.random.default_rng(1893)
p=grid(-1670,1200,-1470,2110,8.4)
p+=r.uniform(-3.4,3.4,p.shape)
x,y=p.T
ok=sh.contains_xy(zone,x,y)&~sh.contains_xy(lake,x,y)
p=p[ok]
mask=sh.STRtree(clear)
h=mask.query(sh.points(p),predicate='intersects')
p=np.delete(p,np.unique(h[0]),axis=0)
w=unary_union(woods);sh.prepare(w)
for (x,y),dense in zip(p,sh.contains_xy(w,*p.T)):
 mountain=((x-468)/480)**2+((y+325)/215)**2<1
 u,v=local(x,y,L.cherry)
 if abs(u)<12 and -170<v<-105:continue
 a,b=local(x,y,L.gym)
 if -20<a<21 and -43<b<-17:continue
 if rng.random()>(.96 if mountain or dense else (.72 if -360<x<320 and -90<y<415 else .46)):continue
 tree(x,y,rng.uniform(9.8,17.3) if dense or mountain else rng.uniform(6.9,14.7),1 if rng.random()<.15 else 0)
# Two rows of flowering cherry trees and the allee to the lake.
for v in [-94.1,-105.8]:
 for u in range(-107,118,7):
  if min(abs(u-j) for j in [-54,0,55])<5:continue
  tree(*world2(L.cherry,u,v+rng.uniform(-.8,.8)),rng.uniform(6.7,8.8),2)
for i in [-1,1]:
 for j in range(-2,7):
  tree(*world2(L.cherry,i*48,j*7-17),rng.uniform(5.5,8),2 if j%3!=0 else 0)
 for j in range(-4,8):tree(*world2(L.gate,i*rng.uniform(17,21),j*8),rng.uniform(7.8,11.9),0)
 for j in range(-7,9):
  tree(*world2(L.admin,i*69,j*10-150),rng.uniform(10,15),0)
 for j in [-25,-18,-10,-3]:
  tree(*world2(L.admin,i*21,j),rng.uniform(10,14.3),1)
 for j in [20,28,37,45,56,63]:
  tree(*world2(L.science,i*j,-22),rng.uniform(6,9.7),0)
  tree(*world2(L.admin,i*j,-32),rng.uniform(5,8.6),0)
 for j in range(-2,4):
  tree(*world2(L.cherry,i*39,j*7),rng.uniform(8.6,13),0)
 for j in range(11):
  tree(*world2(L.cherry,i*(34+j*6),24+rng.uniform(-2,2)),rng.uniform(9,16),0)
 for j in range(6):
  tree(*world2(L.cherry,i*(20+j*6),-29),rng.uniform(3.5,5.6),0 if j%2 else 2)
 for j in range(7):
  tree(*world2(L.cherry,i*(59+j*7),-46),rng.uniform(4.8,7),1)
 for j in range(7):
  tree(*world2(L.gate,i*rng.uniform(13.2,14.4),-15+j*9),rng.uniform(6.8,11),0)
 for j in range(10):
  tree(*world2(L.museum,32*i,j*8-38),rng.uniform(8,13),0)
for j in range(1,36):
 for side in [-1,1]:
  u=120+5.6*j
  tree(*world2(L.cherry,u,-98-.088*(u-120)+side*5.8),rng.uniform(5.8,8.2),2)
for j in range(18):
 for side in [-1,1]:
  tree(-220-3.9*j+side*3.4,157-3.02*j-side*4.1,rng.uniform(5.9,8.4),2)
planted=True
from gardens import avenues
for f,x,y,h,k in avenues():tree(*world2(f,x,y),h,3 if k==0 else k)
# A sparse street canopy on the city side of the western boundary. This is
# decorative planting, clipped against the same road and building exclusions.
west=grid(-1210,-830,-582,271,12.4)
west+=np.random.default_rng(693).uniform(-3,3,west.shape)
keep=~sh.intersects(sh.points(west),zone.buffer(2))
keep[mask.query(sh.points(west),predicate='intersects')[0]]=False
for x,y in west[keep]:
 if rng.random()<.28:tree(x,y,rng.uniform(6.2,13.5))
# Append the closely spaced planted rows after other districts so they don't
# affect the seeded planting order outside the lakeside.
for x,y,h,k in site.planting():tree(x,y,h,k)
for x,y,h,k in west_site.planting():tree(x,y,h,k)
# The three planters on the west edge of the café use the same linked
# crowns and leaf materials as the rest of the lakeside.
for a,b,size in [(-13.85,-2.262,10.5),(-13.97,1.43,9.5),(-13.811,6.94,11.1)]:
 tree(L.coffee[0]+a,L.coffee[1]+b,size,6)
print('Trees',len(trees),flush=True)
(R/'public'/'groves.json').write_text(json.dumps(trees,separators=(',',':')))
s=ImageChops.add(shade.filter(ImageFilter.GaussianBlur(3.2)),shade.filter(ImageFilter.GaussianBlur(9.2)),1.75)
m=255-np.asarray(s).astype('f')*.83
for factor,amp in [(55,10),(10,6),(3,4),(1,3)]:
 m+=np.asarray(Image.fromarray(r.normal(0,amp,(H//factor,W//factor)).astype('f')).resize((W,H),Image.Resampling.BILINEAR))
ground=Image.fromarray((np.array(ground).astype('f')*np.clip(m[:,:,None]/255,.4,1.12)).clip(0,255).astype('uint8'))
ground.save(O/'surface.jpg',quality=90,subsampling=0)
print('Saved',flush=True)

